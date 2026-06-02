import csv
import re
import os

CATEGORIES = [
    {
        'name': 'Tubs',
        'file': r'C:\Users\User\Downloads\dairyland-co-ke-2026-05-25.csv'
    },
    {
        'name': 'Cups',
        'file': r'C:\Users\User\Downloads\dairyland-co-ke-2026-05-25-5.csv'
    },
    {
        'name': 'Sticks and Cones',
        'file': r'C:\Users\User\Downloads\dairyland-co-ke-2026-05-25-6 (1).csv'
    }
]

INDEX_FILE = 'index.html'

def read_products(file_path):
    products = []
    seen_titles = set()
    
    if not os.path.exists(file_path):
        print(f"File not found: {file_path}")
        return products
        
    with open(file_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            title = row.get('title', '').strip()
            if not title or title in seen_titles:
                continue
                
            seen_titles.add(title)
            
            desc = row.get('data', '').strip()
            allergens = row.get('data2', '').replace('Allergens:', '').strip()
            sizes = row.get('data3', '').replace('Available Sizes:', '').strip()
            image = row.get('image', '').strip()
            if not image:
                image = row.get('url', '').strip()
            
            products.append({
                'title': title,
                'desc': desc,
                'allergens': allergens,
                'sizes': sizes,
                'image': image
            })
            
    return products

def generate_category_html(category_name, products):
    html = []
    html.append(f'<h3 class="category-title" style="margin-top: 40px; margin-bottom: 20px; font-size: 2rem; color: var(--clr-pink); text-align: left; border-bottom: 2px solid var(--clr-yellow); padding-bottom: 10px;">{category_name}</h3>')
    html.append('<div class="flavors-grid">')
    
    for p in products:
        img_src = p['image'] if p['image'] else f'https://placehold.co/400x400/FFFDF4/ED7696?text={category_name}'
        sizes_html = f'<p><strong>Sizes:</strong> {p["sizes"]}</p>' if p["sizes"] and p["sizes"].lower() not in ('n/a', 'none') else ''
        allergens_html = f'<p><strong>Allergens:</strong> {p["allergens"]}</p>' if p["allergens"] and p["allergens"].lower() not in ('n/a', 'none') else ''
        
        card = f"""
                <div class="flavor-card fade-in">
                    <img src="{img_src}" alt="{p['title']}" class="flavor-image">
                    <div class="flavor-info">
                        <h3>{p['title']}</h3>
                        <p class="desc">{p['desc']}</p>
                        <div class="flavor-meta">
                            {sizes_html}
                            {allergens_html}
                        </div>
                    </div>
                </div>"""
        html.append(card)
        
    html.append('</div>')
    return "".join(html)

def update_index(html_content):
    if not os.path.exists(INDEX_FILE):
        print(f"Index file not found: {INDEX_FILE}")
        return
        
    with open(INDEX_FILE, 'r', encoding='utf-8') as f:
        content = f.read()
        
    start_marker = '<!-- PRODUCTS WILL BE INJECTED HERE BY SCRIPT -->'
    end_marker = '<!-- END PRODUCTS -->'
    
    if start_marker in content:
        if end_marker in content:
            pattern = re.compile(f'{start_marker}.*?{end_marker}', re.DOTALL)
            new_content = pattern.sub(f'{start_marker}\n{html_content}\n                {end_marker}', content)
        else:
            new_content = content.replace(start_marker, f'{start_marker}\n{html_content}\n                {end_marker}')
            
        with open(INDEX_FILE, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print("Successfully updated index.html with products!")
    else:
        print("Start marker not found in index.html")

if __name__ == '__main__':
    all_html = []
    total_products = 0
    for cat in CATEGORIES:
        products = read_products(cat['file'])
        print(f"Found {len(products)} products in {cat['name']}.")
        total_products += len(products)
        if products:
            cat_html = generate_category_html(cat['name'], products)
            all_html.append(cat_html)
            
    print(f"Total products: {total_products}")
    update_index("\n".join(all_html))
