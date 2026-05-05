from pdf2docx import Converter
import time
import os
import argparse
from PyPDF2 import PdfReader, PdfWriter
import itertools
import string
import pdf2image
import pytesseract
from docx import Document
from PIL import Image

# 确保设置了Tesseract的路径（Windows用户需要设置）
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

os.environ["PATH"] += os.pathsep + r'C:\Program Files\poppler-23.11.0\Library\bin'  # 使用您实际的 poppler 路径

def decrypt_pdf(input_path, password, output_path=None):
    """
    解密PDF文件
    
    参数:
        input_path (str): 加密的PDF文件路径
        password (str): PDF密码
        output_path (str): 解密后的PDF保存路径，如果为None则自动生成
    
    返回:
        str: 解密后的PDF文件路径
    """
    try:
        if output_path is None:
            file_name, ext = os.path.splitext(input_path)
            output_path = f"{file_name}_decrypted{ext}"
            
        # 打开加密的PDF
        reader = PdfReader(input_path)
        
        # 检查是否加密
        if not reader.is_encrypted:
            print("提示：该PDF文件未加密，无需解密")
            return input_path
            
        # 尝试解密
        if not reader.decrypt(password):
            raise ValueError("密码错误，无法解密PDF文件")
            
        # 创建一个新的PDF写入器
        writer = PdfWriter()
        
        # 复制所有页面到新文件
        for page in reader.pages:
            writer.add_page(page)
            
        # 保存解密后的文件
        with open(output_path, "wb") as output_file:
            writer.write(output_file)
            
        print(f"PDF解密成功，已保存到: {output_path}")
        return output_path
        
    except Exception as e:
        print(f"PDF解密过程中出现错误: {str(e)}")
        raise

def try_crack_pdf(pdf_path, method="common"):
    """
    尝试破解PDF密码
    
    参数:
        pdf_path (str): PDF文件路径
        method (str): 破解方法 ("common" 使用常见密码, "brute" 暴力破解)
    
    返回:
        str or None: 成功则返回密码，失败则返回None
    """
    # 常见密码列表
    common_passwords = [
        "", "123456", "password", "admin", "12345678", "123456789", "1234567890",
        "adobe", "123123", "admin123", "test123", "000000", "111111", "123321",
        # 添加更多常见密码...
    ]
    
    reader = PdfReader(pdf_path)
    if not reader.is_encrypted:
        return None
        
    print("开始尝试破解PDF密码...")
    
    if method == "common":
        # 使用常见密码尝试
        for password in common_passwords:
            print(f"尝试密码: {password}")
            try:
                if reader.decrypt(password):
                    print(f"\n成功找到密码: {password}")
                    return password
            except:
                continue
    
    elif method == "brute":
        # 暴力破解（仅尝试4位数字密码，可根据需要修改）
        chars = string.digits  # 仅使用数字
        max_length = 4
        
        for length in range(1, max_length + 1):
            for guess in itertools.product(chars, repeat=length):
                password = ''.join(guess)
                print(f"\r当前尝试: {password}", end='')
                try:
                    if reader.decrypt(password):
                        print(f"\n成功找到密码: {password}")
                        return password
                except:
                    continue
    
    print("\n未能找到正确的密码")
    return None

def convert_pdf_to_images(pdf_path, dpi=300):
    """
    将PDF转换为图片
    """
    try:
        print("正在将PDF转换为图片...")
        images = pdf2image.convert_from_path(pdf_path, dpi=dpi)
        print(f"成功将PDF转换为{len(images)}张图片")
        return images
    except Exception as e:
        print(f"PDF转图片过程中出现错误: {str(e)}")
        raise

def perform_ocr(images):
    """
    对图片进行OCR识别
    """
    print("正在进行OCR文字识别...")
    doc = Document()
    total = len(images)
    
    for i, image in enumerate(images, 1):
        print(f"\r正在处理第 {i}/{total} 页...", end='')
        text = pytesseract.image_to_string(image, lang='chi_sim+eng')  # 使用中文+英文识别
        doc.add_paragraph(text)
        doc.add_page_break()
    
    print("\nOCR识别完成！")
    return doc

def convert_pdf_to_docx(pdf_path, docx_path=None, start_page=0, end_page=None, password=None):
    """
    将PDF文件转换为DOCX格式，支持加密和未加密的PDF
    
    参数:
        pdf_path (str): PDF文件路径
        docx_path (str): 输出DOCX文件路径，如果为None则自动生成
        start_page (int): 起始页码（从0开始）
        end_page (int): 结束页码（如果为None则转换到最后）
        password (str): PDF密码，如果文件加密则需提供
    """
    try:
        # 验证PDF文件是否存在
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"找不到PDF文件: {pdf_path}")
            
        # 如果未指定输出路径，则自动生成
        if docx_path is None:
            docx_path = os.path.splitext(pdf_path)[0] + '.docx'
            
        # 开始计时
        start_time = time.time()
        
        print(f"开始处理: {pdf_path}")
        
        # 检查PDF是否加密
        reader = PdfReader(pdf_path)
        if reader.is_encrypted:
            if password is None:
                print("\n检测到PDF文件已加密，但未提供密码。")
                print("请选择操作：")
                print("1. 输入密码")
                print("2. 尝试使用常见密码破解")
                print("3. 尝试暴力破解（仅限4位数字密码）")
                print("4. 退出程序")
                choice = input("请输入选项 (1/2/3/4): ")
                
                if choice == "1":
                    password = input("请输入PDF密码: ")
                elif choice == "2":
                    password = try_crack_pdf(pdf_path, "common")
                elif choice == "3":
                    password = try_crack_pdf(pdf_path, "brute")
                else:
                    print("程序已退出")
                    return
                    
                if password is None:
                    print("无法获取密码，程序退出")
                    return
                    
                print("正在尝试解密...")
                pdf_path = decrypt_pdf(pdf_path, password)
            else:
                print("检测到加密的PDF文件，正在进行解密...")
                pdf_path = decrypt_pdf(pdf_path, password)
        else:
            print("PDF文件未加密，继续转换...")
            
        # 重新获取页数（使用解密后的文件）
        with open(pdf_path, 'rb') as pdf_file:
            reader = PdfReader(pdf_file)
            total_pages = len(reader.pages)
            
        if end_page is None:
            end_page = total_pages
        else:
            end_page = min(end_page, total_pages)
            
        print(f"PDF总页数: {total_pages}")
        print(f"转换页面范围: {start_page + 1} - {end_page}")
        print(f"输出文件: {docx_path}")
        
        print("正在尝试直接转换...")
        try:
            # 尝试直接转换
            cv = Converter(pdf_path)
            cv.convert(docx_path, start=start_page, end=end_page)
            cv.close()
            
            # 检查转换结果是否包含文字
            doc = Document(docx_path)
            has_text = False
            for para in doc.paragraphs:
                if para.text.strip():
                    has_text = True
                    break
            
            if not has_text:
                print("直接转换未能提取到文字，尝试使用OCR...")
                # 将PDF转换为图片
                images = convert_pdf_to_images(pdf_path)
                # 执行OCR
                doc = perform_ocr(images)
                # 保存结果
                doc.save(docx_path)
                
        except Exception as e:
            print(f"直接转换失败，使用OCR方式...")
            # 将PDF转换为图片
            images = convert_pdf_to_images(pdf_path)
            # 执行OCR
            doc = perform_ocr(images)
            # 保存结果
            doc.save(docx_path)
        
        # 计算耗时
        duration = time.time() - start_time
        
        print(f"\n转换完成！")
        print(f"总耗时: {duration:.2f} 秒")
        print(f"输出文件已保存: {docx_path}")
        
    except Exception as e:
        print(f"\n转换过程中出现错误: {str(e)}")
        raise

def main():
    parser = argparse.ArgumentParser(description='将PDF文件（加密或未加密）转换为DOCX格式')
    parser.add_argument('pdf_path', help='PDF文件路径')
    parser.add_argument('-o', '--output', help='输出DOCX文件路径（可选）')
    parser.add_argument('-s', '--start', type=int, default=0, help='起始页码（从0开始）')
    parser.add_argument('-e', '--end', type=int, help='结束页码（可选）')
    parser.add_argument('-p', '--password', help='PDF密码（如果文件加密）')
    
    args = parser.parse_args()
    
    convert_pdf_to_docx(
        args.pdf_path,
        args.output,
        args.start,
        args.end,
        args.password
    )

if __name__ == "__main__":
    main() 