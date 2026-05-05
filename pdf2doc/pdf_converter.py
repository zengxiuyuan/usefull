from pdf2docx import Converter
import time
import os
import argparse
from PyPDF2 import PdfReader

def convert_pdf_to_docx(pdf_path, docx_path=None, start_page=0, end_page=None):
    """
    将PDF文件转换为DOCX格式
    
    参数:
        pdf_path (str): PDF文件的路径
        docx_path (str): 输出DOCX文件的路径，如果为None则自动生成
        start_page (int): 起始页码（从0开始）
        end_page (int): 结束页码（如果为None则转换到最后）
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
        
        print(f"开始转换: {pdf_path}")
        print(f"输出文件: {docx_path}")
        
        # 获取PDF总页数
        with open(pdf_path, 'rb') as pdf_file:
            pdf_reader = PdfReader(pdf_file)
            total_pages = len(pdf_reader.pages)
        
        if end_page is None:
            end_page = total_pages
        else:
            end_page = min(end_page, total_pages)
            
        print(f"PDF总页数: {total_pages}")
        print(f"转换页面范围: {start_page + 1} - {end_page}")
        
        # 创建转换器对象并执行转换
        cv = Converter(pdf_path)
        cv.convert(docx_path, start=start_page, end=end_page)
        cv.close()
        
        # 计算耗时
        duration = time.time() - start_time
        
        print(f"\n转换完成！")
        print(f"总耗时: {duration:.2f} 秒")
        print(f"输出文件已保存: {docx_path}")
        
    except Exception as e:
        print(f"\n转换过程中出现错误: {str(e)}")
        raise

def main():
    # 创建命令行参数解析器
    parser = argparse.ArgumentParser(description='将PDF文件转换为DOCX格式')
    parser.add_argument('pdf_path', help='PDF文件路径')
    parser.add_argument('-o', '--output', help='输出DOCX文件路径（可选）')
    parser.add_argument('-s', '--start', type=int, default=0, help='起始页码（从0开始）')
    parser.add_argument('-e', '--end', type=int, help='结束页码（可选）')
    
    args = parser.parse_args()
    
    # 执行转换
    convert_pdf_to_docx(
        args.pdf_path,
        args.output,
        args.start,
        args.end
    )

if __name__ == "__main__":
    main() 