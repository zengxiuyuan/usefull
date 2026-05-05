import os
import requests
from bs4 import BeautifulSoup
from docx import Document
from urllib.parse import urljoin

# 初始化全局变量
BASE_URL = "http://62.108.178.35:2080/v6.14/books/ker/default.htm"
OUTPUT_DIR = "Abaqus_Doc"
DOC_FILENAME = "Abaqus_Documentation.docx"

# 创建保存目录
os.makedirs(OUTPUT_DIR, exist_ok=True)


def fetch_html(url):
    """获取网页 HTML"""
    try:
        response = requests.get(url, timeout=5)  # 设置超时时间为5秒
        response.raise_for_status()  # 检查 HTTP 请求是否成功
        return response.text
    except requests.RequestException as e:
        print(f"Error fetching {url}: {e}")
        return None


def parse_html(html):
    """解析网页 HTML，提取主要内容"""
    soup = BeautifulSoup(html, "html.parser")

    # 提取标题和正文内容，这里可根据实际网页结构灵活调整查找方式
    title = soup.title.string if soup.title else "No Title"
    main_content = soup.find("div", {"class": "main-content"})
    if main_content is None:
        # 如果按照原方式没找到，尝试其他可能的通用结构查找正文，比如直接获取body下的所有文本（示例，可按需完善）
        main_content = soup.body
    # 提取文本
    text = title + "\n\n"
    if main_content:
        text += "\n".join([p.get_text() for p in main_content.find_all("p")])
    return title, text


def save_to_docx(title, content, doc_path):
    """将内容保存为 DOCX 文件"""
    doc = Document()
    doc.add_heading(title, level=1)
    doc.add_paragraph(content)
    doc.save(doc_path)


def crawl_and_save(base_url, output_dir, doc_filename):
    """爬取主页面及其关联子页面并保存为 Word 文件"""
    print(f"Fetching base URL: {base_url}")
    html = fetch_html(base_url)
    if not html:
        return

    # 解析主页面
    title, main_text = parse_html(html)

    # 保存主页面内容
    doc_path = os.path.join(output_dir, doc_filename)
    save_to_docx(title, main_text, doc_path)
    print(f"Saved main page to {doc_path}")

    # 找到子链接，爬取更多内容
    soup = BeautifulSoup(html, "html.parser")
    links = soup.find_all("a", href=True)
    visited_urls = set()  # 用于记录已经访问过的链接，去重
    for link in links:
        sub_url = link['href']
        if not sub_url.startswith("http"):  # 处理相对链接
            sub_url = urljoin(base_url, sub_url)  # 使用urllib.parse.urljoin正确处理相对链接转绝对链接
        if sub_url not in visited_urls:  # 去重
            visited_urls.add(sub_url)
            print(f"Fetching subpage: {sub_url}")
            sub_html = fetch_html(sub_url)
            if sub_html:
                sub_title, sub_text = parse_html(sub_html)
                # 对标题进行处理，去除非法文件名字符，保证能正常保存文件
                valid_sub_title = "".join([c for c in sub_title if c.isalnum() or c in "._-"])
                sub_doc_path = os.path.join(output_dir, f"{valid_sub_title}.docx")
                save_to_docx(sub_title, sub_text, sub_doc_path)
                print(f"Saved subpage to {sub_doc_path}")


# 执行爬取和保存任务
crawl_and_save(BASE_URL, OUTPUT_DIR, DOC_FILENAME)