import argparse
import os
import json
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from openai import OpenAI
from wordpress_xmlrpc import Client, WordPressPost
from wordpress_xmlrpc.methods.posts import NewPost

# ==========================================
# CONFIGURATION SETTINGS (Fill these out)
# ==========================================
OPENAI_API_KEY = "your_openai_api_key_here"
WP_URL = "https://yourwebsite.com/xmlrpc.php"
WP_USERNAME = "your_wp_username"
WP_PASSWORD = "your_wp_application_password"
# ==========================================

# Initialize OpenAI client
client = OpenAI(api_key=OPENAI_API_KEY)

def rewrite_article(source_text, user_category=None):
    """
    Rewrites a source article into an SEO-optimized article and assigns a category.
    Handles single or multiple sources and correctly embeds images.
    """
    system_prompt = """You are an expert blog writer and SEO specialist. Your task is to rewrite the provided source content into a highly engaging, 100% SEO-optimized article. Strictly ensure the plagiarism is less than 7%.
Write in a friendly, conversational tone. Never use fluff. Every sentence must add value. Write for a general audience aged 25-45.
You must adhere 100% to SEO guidelines.
If the input contains content from multiple sources, you MUST combine all the information from all sources cohesively into ONE single, unified, comprehensive article.
If the input contains content from one source, rewrite the full article content 100% related to the source.
The source content includes image placeholders in the format [IMAGE: src | ALT: alt]. You MUST include ALL of these images in the rewritten article at the 100% accurate and most relevant places based on the context. When inserting an image, output it as an actual HTML tag: <img src='src' alt='alt' />. Do not omit any images from the source."""

    # Load SEO Guidelines if the file exists
    try:
        with open('seoguidelines.md', 'r', encoding='utf-8') as f:
            seo_guidelines = f.read()
            system_prompt += f"\n\nCRITICAL SEO GUIDELINES TO FOLLOW:\n{seo_guidelines}"
    except FileNotFoundError:
        pass

    category_instruction = f"Assign a category that matches the source category. If none is obvious, use '{user_category}'." if user_category else "Assign a single category that matches the source category."

    user_prompt = f"""Rewrite the following source material into a complete, publish-ready blog post with the following specs:

    ARTICLE TYPE   : Rewritten/Enhanced Article
    TONE           : professional yet friendly
    AUDIENCE       : General Audience

    REQUIRED STRUCTURE:
    1. SEO Title (max 60 characters, catchy)
    2. Meta Description (max 160 characters, add curiosity hook)
    3. URL Slug (short, keyword-rich, hyphens only)
    4. Article Body (HTML Format):
       - Engaging hook intro
       - Clear H2 headings
       - Well-structured paragraphs and H3 sub-sections where needed
       - ALL original images inserted at the exact relevant places using HTML <img> tags
       - "Key Takeaways" box at end
       - Conclusion with CTA
    5. Focus Keywords: List 5 relevant keywords used in the article
    6. Suggested Tags: List 5 relevant tags
    7. Category: {category_instruction}

    OUTPUT FORMAT: Return as a valid JSON object with the following exact keys:
    seo_title, meta_description, slug, body_html, focus_keywords, tags, category
    
    SOURCE MATERIAL:
    {source_text}
    """

    print(f"[*] Rewriting article...")
    
    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            response_format={ "type": "json_object" },
            temperature=0.7
        )

        article_data = json.loads(response.choices[0].message.content)
        return article_data
        
    except Exception as e:
        print(f"[!] Error rewriting article: {e}")
        return None

def publish_to_wordpress(article_data):
    """
    Publishes the generated article to a WordPress site via XML-RPC.
    """
    print("[*] Connecting to WordPress...")
    
    if not all([WP_URL, WP_USERNAME, WP_PASSWORD]):
        print("[!] Error: WordPress credentials are not properly set in the .env file.")
        return

    try:
        wp = Client(WP_URL, WP_USERNAME, WP_PASSWORD)
        slug = article_data.get('slug', 'article')
        
        post = WordPressPost()
        post.title = article_data.get('seo_title', 'Untitled')
        
        content = article_data.get('body_html', '')
        post.content = content
        post.slug = slug
        
        # Tags and Category
        category = article_data.get('category', 'Uncategorized')
        tags = article_data.get('tags', [])
        
        if isinstance(category, str):
            category = [category]
            
        post.terms_names = {
            'post_tag': tags,
            'category': category
        }
        
        # Setting Meta Description for SEO (Works for RankMath, change to _yoast_wpseo_metadesc for Yoast)
        post.custom_fields = []
        post.custom_fields.append({
            'key': 'rank_math_description',
            'value': article_data.get('meta_description', '')
        })

        post.post_status = 'draft' 
        
        print("[*] Publishing the article...")
        try:
            post_id = wp.call(NewPost(post))
        except Exception as wp_e:
            if '401' in str(wp_e) and 'taxonomies' in str(wp_e):
                print(f"[!] Warning: Not allowed to create new categories/tags. Retrying without them...")
                post.terms_names = {}
                post_id = wp.call(NewPost(post))
            else:
                raise wp_e

        print(f"[+] Successfully published as draft! Post ID: {post_id}")
        return post_id
        
    except Exception as e:
        print(f"[!] Error publishing to WordPress: {e}")

def fetch_content(source):
    if source.startswith('http://') or source.startswith('https://'):
        print(f"[*] Fetching URL: {source}")
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = requests.get(source, headers=headers, timeout=15)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            
            container = soup.find('article')
            if not container:
                container = soup.find('main')
            if not container:
                container = soup.find('div', class_=lambda c: c and isinstance(c, str) and any(x in c.lower() for x in ['content', 'post', 'article']))
            if not container:
                container = soup.body
                
            content_parts = []
            if container:
                for element in container.find_all(['p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'img', 'ul', 'ol', 'li']):
                    if element.name == 'img':
                        src = element.get('src') or element.get('data-src')
                        alt = element.get('alt', '')
                        if src:
                            src = urljoin(source, src)
                            content_parts.append(f"[IMAGE: {src} | ALT: {alt}]")
                    else:
                        text = element.get_text(strip=True)
                        if text:
                            content_parts.append(text)
                            
            return "\n\n".join(content_parts)
        except Exception as e:
            print(f"[!] Error fetching URL {source}: {e}")
            return ""
    else:
        print(f"[*] Reading file: {source}")
        try:
            with open(source, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            print(f"[!] Error reading file {source}: {e}")
            return ""

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Rewrite and publish an SEO optimized article from one or more sources.")
    parser.add_argument("--sources", nargs='+', required=True, help="One or more URLs or paths to text files containing the source articles.")
    parser.add_argument("--category", type=str, required=False, help="Optional fallback or suggested category.")
    
    args = parser.parse_args()
    
    combined_source_content = ""
    for i, source in enumerate(args.sources):
        content = fetch_content(source)
        if content:
            combined_source_content += f"\n\n--- SOURCE {i+1} ---\n\n{content}"
    
    if not combined_source_content.strip():
        print("[!] No content could be extracted from the provided sources.")
        exit(1)
        
    # 1. Generate text article
    article = rewrite_article(combined_source_content, args.category)
    
    if article:
        print(f"\n[+] Generated SEO Title: {article.get('seo_title')}")
        print(f"[+] Assigned Category: {article.get('category')}")
        print(f"[+] Focus Keywords: {', '.join(article.get('focus_keywords', []))}\n")
        
        # 2. Publish to WordPress
        publish_to_wordpress(article)
