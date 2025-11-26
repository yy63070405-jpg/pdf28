#!/usr/bin/env python3
"""
PDF 转换测试脚本
用于诊断 PDF 到 Word 转换问题
"""

import os
import sys
from PyPDF2 import PdfReader
from pdf2image import convert_from_path
from docx import Document
from docx.shared import Inches

# 检查 OCR 是否可用
try:
    import pytesseract
    OCR_AVAILABLE = True
    print("✓ Tesseract OCR 可用")
except ImportError:
    OCR_AVAILABLE = False
    print("✗ Tesseract OCR 不可用")


def diagnose_pdf(pdf_path):
    """诊断 PDF 文件"""
    print(f"\n{'='*60}")
    print(f"诊断 PDF 文件: {pdf_path}")
    print(f"{'='*60}\n")
    
    if not os.path.exists(pdf_path):
        print(f"❌ 文件不存在: {pdf_path}")
        return
    
    # 1. 基本信息
    print("1. 基本信息:")
    print(f"   文件大小: {os.path.getsize(pdf_path) / 1024:.2f} KB")
    
    try:
        reader = PdfReader(pdf_path)
        print(f"   页数: {len(reader.pages)}")
        
        if reader.metadata:
            print(f"   标题: {reader.metadata.get('/Title', 'N/A')}")
            print(f"   作者: {reader.metadata.get('/Author', 'N/A')}")
            print(f"   创建者: {reader.metadata.get('/Creator', 'N/A')}")
    except Exception as e:
        print(f"   ❌ 无法读取 PDF 信息: {str(e)}")
        return
    
    # 2. 文本提取测试
    print("\n2. 文本提取测试:")
    total_text_length = 0
    for page_num, page in enumerate(reader.pages, 1):
        text = page.extract_text()
        text_length = len(text.strip()) if text else 0
        total_text_length += text_length
        
        status = "✓ 有文本" if text_length > 20 else "⚠ 文本太少或无文本"
        print(f"   第 {page_num} 页: {text_length} 字符 - {status}")
        
        if text_length > 0 and text_length < 100:
            print(f"      内容预览: {text[:50]}...")
    
    print(f"\n   总文本长度: {total_text_length} 字符")
    
    # 3. 图像转换测试
    print("\n3. 图像转换测试:")
    try:
        images = convert_from_path(pdf_path, dpi=100)  # 低 DPI 用于测试
        print(f"   ✓ 成功转换为 {len(images)} 张图像")
        
        for i, img in enumerate(images, 1):
            print(f"   第 {i} 页图像: {img.size[0]}x{img.size[1]} 像素, 模式: {img.mode}")
    except Exception as e:
        print(f"   ❌ 图像转换失败: {str(e)}")
    
    # 4. OCR 测试
    if OCR_AVAILABLE:
        print("\n4. OCR 测试:")
        try:
            images = convert_from_path(pdf_path, dpi=200, first_page=1, last_page=1)
            if images:
                ocr_text = pytesseract.image_to_string(images[0], lang='eng+chi_sim')
                ocr_length = len(ocr_text.strip())
                print(f"   第 1 页 OCR 结果: {ocr_length} 字符")
                if ocr_length > 0:
                    print(f"   内容预览: {ocr_text[:100]}...")
        except Exception as e:
            print(f"   ❌ OCR 失败: {str(e)}")
    else:
        print("\n4. OCR 测试: 跳过 (Tesseract 未安装)")
    
    # 5. 建议
    print("\n" + "="*60)
    print("建议:")
    if total_text_length > 100:
        print("✓ 此 PDF 包含可提取的文本，应该能正常转换")
    elif OCR_AVAILABLE:
        print("⚠ 此 PDF 文本较少，将使用 OCR 或嵌入图片")
    else:
        print("⚠ 此 PDF 文本较少，且 OCR 不可用，将嵌入图片")
        print("  建议: 安装 Tesseract OCR 以提高转换效果")
        print("  命令: apt-get install tesseract-ocr tesseract-ocr-chi-sim")
    print("="*60 + "\n")


def test_conversion(pdf_path, output_path):
    """测试完整转换流程"""
    print(f"\n{'='*60}")
    print(f"测试转换: {pdf_path} -> {output_path}")
    print(f"{'='*60}\n")
    
    try:
        # 导入服务
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from app.services.pdf_service import PDFService
        
        # 执行转换
        PDFService.pdf_to_word(pdf_path, output_path, use_ocr=True)
        
        print(f"\n✓ 转换成功!")
        print(f"  输出文件: {output_path}")
        print(f"  文件大小: {os.path.getsize(output_path) / 1024:.2f} KB")
        
        # 检查 Word 文档内容
        doc = Document(output_path)
        print(f"  段落数: {len(doc.paragraphs)}")
        print(f"  图片数: {len(doc.inline_shapes)}")
        
        text_content = '\n'.join([p.text for p in doc.paragraphs if p.text.strip()])
        print(f"  文本长度: {len(text_content)} 字符")
        
        if len(text_content) < 50 and len(doc.inline_shapes) == 0:
            print("\n⚠ 警告: 生成的 Word 文档内容很少，可能转换不完整")
        
    except Exception as e:
        print(f"\n❌ 转换失败: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("使用方法:")
        print(f"  诊断: python {sys.argv[0]} <PDF文件路径>")
        print(f"  转换: python {sys.argv[0]} <PDF文件路径> <输出Word路径>")
        print("\n示例:")
        print(f"  python {sys.argv[0]} test.pdf")
        print(f"  python {sys.argv[0]} test.pdf output.docx")
        sys.exit(1)
    
    pdf_file = sys.argv[1]
    
    # 诊断
    diagnose_pdf(pdf_file)
    
    # 如果提供了输出路径，进行转换测试
    if len(sys.argv) >= 3:
        output_file = sys.argv[2]
        test_conversion(pdf_file, output_file)
