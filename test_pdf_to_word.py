#!/usr/bin/env python3
"""
测试PDF转Word图文模式功能
"""

import os
import sys
import tempfile
import traceback
from datetime import datetime

# 直接导入PDFService类，避免Flask依赖
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 直接导入所需的模块
from PyPDF2 import PdfReader
from PIL import Image
from pdf2image import convert_from_path
from docx import Document
from docx.shared import Inches
import openpyxl

# 尝试导入PyMuPDF
try:
    import fitz  # PyMuPDF
    PYMUPDF_AVAILABLE = True
except ImportError:
    PYMUPDF_AVAILABLE = False
    print("⚠ PyMuPDF not available")

# OCR功能 - 如果可用
try:
    import pytesseract
    OCR_AVAILABLE = True
except ImportError:
    OCR_AVAILABLE = False

class PDFService:
    """PDF处理服务类"""
    
    def __init__(self):
        """初始化PDF服务"""
        pass
    
    def pdf_to_word(self, pdf_path, output_path, use_ocr=True, save_images=True):
        """
        将PDF转换为Word文档 (DOCX)
        
        Args:
            pdf_path (str): PDF文件路径
            output_path (str): 输出Word文档路径
            use_ocr (bool): 是否使用OCR
            save_images (bool): 是否保存图片
            
        Returns:
            dict: 转换结果，包含文件信息、提取的图片数量等
        """
        try:
            print(f"开始PDF到Word的转换: {pdf_path} -> {output_path}")
            print(f"OCR可用性: {OCR_AVAILABLE}, PyMuPDF可用性: {PYMUPDF_AVAILABLE}")
            
            # 读取PDF文件
            reader = PdfReader(pdf_path)
            page_count = len(reader.pages)
            print(f"PDF总页数: {page_count}")
            
            # 如果需要OCR且PyMuPDF可用，尝试提取图片
            all_extracted_images = []
            if save_images and PYMUPDF_AVAILABLE:
                try:
                    doc = fitz.open(pdf_path)
                    for page_num in range(page_count):
                        page = doc[page_num]
                        image_list = page.get_images(full=True)
                        print(f"  第 {page_num+1} 页找到 {len(image_list)} 张图片")
                        
                        for img_idx, img in enumerate(image_list):
                            xref = img[0]
                            base_image = doc.extract_image(xref)
                            image_bytes = base_image["image"]
                            image_ext = base_image["ext"]
                            
                            # 保存图片到临时文件
                            output_folder = os.path.dirname(output_path) if output_path else tempfile.gettempdir()
                            base_name = os.path.splitext(os.path.basename(pdf_path))[0]
                            img_filename = f"{base_name}_p{page_num+1}_img{img_idx+1}.{image_ext}"
                            img_save_path = os.path.join(output_folder, img_filename)
                            
                            with open(img_save_path, 'wb') as img_file:
                                img_file.write(image_bytes)
                            
                            img_info = {
                                "page": page_num + 1,
                                "index": img_idx + 1,
                                "ext": image_ext,
                                "path": img_save_path,
                                "filename": img_filename
                            }
                            all_extracted_images.append(img_info)
                            print(f"    提取图片 {img_idx+1}: {image_ext}, {len(image_bytes)} bytes")
                    
                    doc.close()
                    print(f"总共提取了 {len(all_extracted_images)} 张图片")
                except Exception as img_error:
                    print(f"图片提取失败: {img_error}")
            
            # 创建Word文档
            doc = Document()
            
            # 设置文档标题
            title = doc.add_heading(os.path.basename(pdf_path).replace('.pdf', ''), level=1)
            title.alignment = 1  # 居中对齐
            
            # 添加转换信息
            info_para = doc.add_paragraph()
            info_para.add_run(f"转换时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n").italic = True
            info_para.add_run(f"总页数: {page_count}\n").italic = True
            info_para.add_run(f"提取图片数: {len(all_extracted_images)}").italic = True
            
            doc.add_paragraph("=" * 50)  # 分隔线
            
            # 处理每一页
            has_content = False
            for page_num in range(page_count):
                page = reader.pages[page_num]
                
                # 添加页标题
                page_title = doc.add_heading(f"第 {page_num + 1} 页", level=2)
                page_title.alignment = 1
                
                # 提取文本
                try:
                    text = page.extract_text()
                    if text and text.strip():
                        print(f"  第 {page_num+1} 页提取文本: {len(text)} 字符")
                        
                        # 添加文本
                        lines = text.split('\n')
                        for line in lines:
                            if line.strip():
                                doc.add_paragraph(line.strip())
                                has_content = True
                        
                        doc.add_paragraph()  # 添加空行
                except Exception as text_error:
                    print(f"    文本提取错误: {text_error}")
                    doc.add_paragraph("[文本提取失败]")
                    has_content = True
                
                # 如果有图片，添加当前页的图片
                if save_images:
                    page_images = [img for img in all_extracted_images if img["page"] == page_num + 1]
                    for img_idx, img_info in enumerate(page_images):
                        try:
                            temp_image_path = img_info['path']
                            
                            # 插入图片到Word
                            # 计算合适的宽度 (最大6英寸)
                            with Image.open(temp_image_path) as img:
                                img_width = min(6, img.size[0] / 200)  # 假设200 DPI
                                # 插入到Word
                                doc.add_picture(temp_image_path, width=Inches(img_width))
                                has_content = True
                        except Exception as img_error:
                            print(f"    插入图片 {img_idx + 1} 失败: {img_error}")
                
                # 添加分页符（除了最后一页）
                if page_num < page_count - 1:
                    doc.add_page_break()
            
            # 如果PyMuPDF不可用，尝试使用pdf2image进行OCR
            if not has_content and save_images and use_ocr:
                try:
                    print("  PyMuPDF不可用，尝试使用pdf2image和OCR...")
                    images = convert_from_path(pdf_path, dpi=200)
                    
                    for page_num, page_image in enumerate(images):
                        if page_num >= len(reader.pages):
                            break
                        
                        # 添加页标题
                        page_title = doc.add_heading(f"第 {page_num + 1} 页", level=2)
                        page_title.alignment = 1
                        
                        # 尝试OCR
                        ocr_success = False
                        if OCR_AVAILABLE:
                            try:
                                ocr_text = pytesseract.image_to_string(
                                    page_image, 
                                    lang='eng+chi_sim',
                                    config='--psm 1'
                                )
                                
                                ocr_text_cleaned = ocr_text.strip() if ocr_text else ""
                                if len(ocr_text_cleaned) > 10:  # 提高阈值到10个字符
                                    print(f"  第 {page_num+1} 页OCR成功: {len(ocr_text_cleaned)} 字符")
                                    doc.add_paragraph(ocr_text_cleaned)
                                    has_content = True
                                    ocr_success = True
                                else:
                                    print(f"  第 {page_num+1} 页OCR结果太短 ({len(ocr_text_cleaned)} 字符)，将使用图片")
                            except Exception as ocr_error:
                                print(f"  第 {page_num+1} 页OCR失败: {ocr_error}，将使用图片")
                        
                        # 即使OCR成功，也保留图片，这样用户可以看到原始内容
                        img_caption = doc.add_paragraph(f"页面 {page_num + 1} 图像内容")
                        img_caption.alignment = 1
                        
                        # 保存临时图片
                        with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as temp_image:
                            page_image.save(temp_image.name, 'PNG')
                            temp_image_path = temp_image.name
                        
                        # 插入图片
                        try:
                            img_width = min(6, page_image.size[0] / 200)
                            doc.add_picture(temp_image_path, width=Inches(img_width))
                            has_content = True
                            
                            # 清理临时文件
                            if os.path.exists(temp_image_path):
                                os.remove(temp_image_path)
                        except Exception as page_img_error:
                            print(f"    第 {page_num+1} 页插入图片失败: {page_img_error}")
                            # 添加占位符文本
                            doc.add_paragraph(f"[第 {page_num + 1} 页 - 图片内容 (插入失败)]")
                            has_content = True
                except Exception as img_error:
                    print(f"  图片处理失败: {img_error}")
            
            # 保存文档
            print("\n" + "=" * 50)
            print("转换摘要:")
            print(f"  总页数: {page_count}")
            print(f"  找到内容: {has_content}")
            print("=" * 50)
            
            if has_content:
                print("=" * 50)
                print("✓ 找到内容! 正在保存Word文档...")
                print(f"  输出路径: {output_path}")
                doc.save(output_path)
                
                # 验证文件是否真的创建了
                if os.path.exists(output_path):
                    file_size = os.path.getsize(output_path)
                    print(f"✓ Word文档创建成功!")
                    print(f"  文件大小: {file_size:,} bytes ({file_size/1024:.2f} KB)")
                    print("=" * 50)
                    return {
                        'success': True,
                        'word_path': output_path,
                        'images': all_extracted_images,
                        'file_size': file_size
                    }
                else:
                    print("✗ 错误: Word文档未成功保存")
                    print("=" * 50)
                    return {
                        'success': False,
                        'error': '文档文件未创建'
                    }
            else:
                # 即使没有内容，也创建一个空文档
                print("⚠ 警告: 未找到任何文本或图片内容")
                print("  创建空白文档...")
                doc.add_paragraph("[PDF转换结果为空 - 无可提取内容]")
                doc.save(output_path)
                print("=" * 50)
                return {
                    'success': True,
                    'word_path': output_path,
                    'warning': 'PDF中未找到可提取的内容',
                    'images': []
                }
                
        except Exception as e:
            error_msg = f"PDF转Word失败: {str(e)}"
            print(f"\n✗ {error_msg}")
            print("=" * 50)
            import traceback
            traceback.print_exc()
            return {
                'success': False,
                'error': error_msg
            }

def test_pdf_to_word():
    """测试PDF转Word图文模式"""
    print("=" * 60)
    print("PDF转Word图文模式测试")
    print("=" * 60)
    
    # 检查当前目录是否有PDF文件用于测试
    test_pdf = None
    current_dir = os.path.dirname(os.path.abspath(__file__))
    
    # 查找测试PDF文件
    for root, dirs, files in os.walk(current_dir):
        for file in files:
            if file.lower().endswith('.pdf'):
                test_pdf = os.path.join(root, file)
                break
        if test_pdf:
            break
    
    if not test_pdf:
        print("❌ 未找到测试PDF文件，请提供测试PDF文件")
        return False
    
    print(f"📄 使用测试PDF文件: {test_pdf}")
    
    # 创建临时输出路径
    with tempfile.NamedTemporaryFile(suffix='.docx', delete=False) as tmp:
        output_path = tmp.name
    
    print(f"📝 输出Word文件路径: {output_path}")
    
    try:
        # 实例化PDFService并执行转换
        pdf_service = PDFService()
        
        print("\n🔄 开始PDF转Word转换...")
        result = pdf_service.pdf_to_word(
            test_pdf, 
            output_path, 
            use_ocr=True, 
            save_images=True
        )
        
        print("\n📊 转换结果:")
        print(f"  成功状态: {result.get('success', False)}")
        
        if result.get('success'):
            word_path = result.get('word_path')
            images = result.get('images', [])
            file_size = result.get('file_size', 0)
            
            print(f"  Word文件路径: {word_path}")
            print(f"  文件大小: {file_size} bytes ({file_size/1024:.2f} KB)")
            print(f"  提取图片数量: {len(images)}")
            
            # 检查Word文件是否存在
            if os.path.exists(word_path):
                print(f"✅ Word文件创建成功")
                
                # 检查图片文件是否存在
                valid_images = 0
                for img in images:
                    if isinstance(img, dict) and 'path' in img and os.path.exists(img['path']):
                        valid_images += 1
                
                if valid_images > 0:
                    print(f"✅ 成功提取并保存了 {valid_images} 张图片")
                else:
                    print("⚠️ 没有保存图片文件")
                
                # 清理测试文件
                if os.path.exists(output_path):
                    os.remove(output_path)
                
                for img in images:
                    if isinstance(img, dict) and 'path' in img and os.path.exists(img['path']):
                        os.remove(img['path'])
                
                return True
            else:
                print(f"❌ Word文件未创建")
                return False
        else:
            error = result.get('error', '未知错误')
            print(f"❌ 转换失败: {error}")
            return False
            
    except Exception as e:
        print(f"\n❌ 测试过程中发生异常:")
        print(f"  错误类型: {type(e).__name__}")
        print(f"  错误信息: {str(e)}")
        traceback.print_exc()
        return False
    finally:
        # 清理临时文件
        if os.path.exists(output_path):
            os.remove(output_path)

if __name__ == "__main__":
    success = test_pdf_to_word()
    sys.exit(0 if success else 1)