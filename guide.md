# SEOWriter - Article Rewriting & Publishing Guide

## Overview
This script is designed to take an existing source article (provided in a local text file), completely rewrite it into a highly engaging, SEO-optimized blog post using the OpenAI API, and automatically publish it as a draft to your WordPress website.

In accordance with specific project requirements, **this script does NOT use AI to generate images**.

## Features
- **Article Rewriting**: Thoroughly rewrites any source article to improve its tone, readability, and SEO structuring without losing facts.
- **Automated Categorization**: Instructs the AI model to determine and set the category based on the source article content dynamically.
- **SEO-Optimized**: Automatically formats the article with proper H2/H3 tags, bolded structures, "Key Takeaways" sections, Meta descriptions, and keyword-rich URL slugs.
- **Automated WordPress Publishing**: Connects directly to your server and uploads the newly generated article and its metadata as a Draft to your WordPress site over XML-RPC.

## Requirements & Setup

### 1. Install Dependencies
Ensure you have the necessary dependencies installed on your system. You can install them by running:
```bash
pip.exe install -r requirements.txt
```

### 2. Environment Variables (`.env`)
You need to create a `.env` file in the root workspace directory with the appropriate variables:
```dotenv
OPENAI_API_KEY=your_openai_api_key_here
WP_URL=https://yourwebsite.com/xmlrpc.php
WP_USERNAME=your_wp_username
WP_PASSWORD=your_wp_application_password
```
*(Note: It is considered a best practice to use a WordPress Application Password instead of your standard admin password to significantly improve security.)*

## How to Execute the Script

### Command Line Arguments
- `--source_file` **(Required)**: The path to a text file containing the original source article you want to rewrite.
- `--category` *(Optional)*: A fallback or suggested category. If omitted, the AI is prompted to dynamically determine the most accurate matching category from the text itself.

### Steps to Run

1. **Prepare your Source Article:**
   Save the entire original source article text into a basic text file, for example `article_to_rewrite.txt`.

2. **Run the Script:**
   Execute the `generate_article.py` script via the command line, pointing to your prepared source file:
   ```bash
   python generate_article.py --source_file article_to_rewrite.txt
   ```
   
   **Example with a fallback category included:**
   ```bash
   python generate_article.py --source_file article_to_rewrite.txt --category "Technology"
   ```

3. **What Happens Next?**
   - The script immediately extracts the text from your file.
   - It forwards the source material text to OpenAI's GPT-4o with strict guidelines to thoroughly rewrite it in an engaging manner and improve the technical formatting structure.
   - The AI identifies and matches the article's natural category.
   - The complete formatted article payload (receiving Title, Slugs, Formatting, SEO details) is parsed as a JSON response and then successfully handed over to the WordPress handling function.
   - It authenticates into your active WP integration and publishes a newly structured **draft** formatted properly.

## Maintenance and Further Edits
Whenever there are newly requested changes, functional logic, or configuration variables appended to the base writing script `generate_article.py`, ensure that this `guide.md` documentation file is subsequently amended to consistently represent current script functionalities.
