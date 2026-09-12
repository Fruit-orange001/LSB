import os
import math
import random
from PIL import Image
import binascii

class LSBSteganography:
    def __init__(self):
        self.cover_image = None
        self.stego_image = None
        
    def text_to_binary(self, text):
        """将文本转换为二进制字符串"""
        binary = ''.join(format(ord(i), '08b') for i in text)
        return binary
    
    def binary_to_text(self, binary):
        """将二进制字符串转换为文本"""
        text = ''
        for i in range(0, len(binary), 8):
            byte = binary[i:i+8]
            if len(byte) == 8:
                text += chr(int(byte, 2))
        return text
    
    def create_test_image(self, width=400, height=300):
        """创建测试图像"""
        # 创建渐变图像
        image = Image.new('RGB', (width, height))
        pixels = image.load()
        
        for i in range(height):
            for j in range(width):
                # 创建彩色渐变
                r = int((i / height) * 255)
                g = int((j / width) * 255)
                b = int((i + j) / (height + width) * 255)
                pixels[j, i] = (r, g, b)
        
        return image
    
    def encode(self, image_path=None, secret_text="", output_path="stego_image.png"):
        """将秘密信息嵌入到图像中"""
        # 读取或创建图像
        if image_path and os.path.exists(image_path):
            self.cover_image = Image.open(image_path)
        else:
            print("创建测试图像...")
            self.cover_image = self.create_test_image()
            if image_path:
                self.cover_image.save(image_path)
                print(f"已创建测试图像: {image_path}")
        
        # 转换为RGB模式
        if self.cover_image.mode != 'RGB':
            self.cover_image = self.cover_image.convert('RGB')
        
        # 将秘密文本转换为二进制
        binary_secret = self.text_to_binary(secret_text)
        
        # 添加终止标记
        binary_secret += '1111111111111110'  # 16位终止标记
        
        # 获取图像尺寸
        width, height = self.cover_image.size
        max_bits = width * height * 3  # 3个通道 r g b
        
        # 检查容量
        if len(binary_secret) > max_bits:
            raise ValueError(f"秘密信息太大，无法嵌入到图像中。需要: {len(binary_secret)} bits, 可用: {max_bits} bits")
        
        # 创建副本
        self.stego_image = self.cover_image.copy()
        pixels = self.stego_image.load()
        
        # 嵌入过程
        data_index = 0
        embedding_log = []
        
        print("开始嵌入信息...")
        for i in range(height):
            for j in range(width):
                if data_index >= len(binary_secret):
                    break
                # 获取当前像素值
                r, g, b = pixels[j, i]
                
                # 嵌入到红色通道
                if data_index < len(binary_secret):
                    r = (r & 0xFE) | int(binary_secret[data_index])
                    data_index += 1
                else:
                    new_r = r
                
                # 嵌入到绿色通道
                if data_index < len(binary_secret):
                    new_g = (g & 0xFE) | int(binary_secret[data_index])
                    data_index += 1
                else:
                    new_g = g
                
                # 嵌入到蓝色通道
                if data_index < len(binary_secret):
                    new_b = (b & 0xFE) | int(binary_secret[data_index])
                    data_index += 1
                else:
                    new_b = b
                
                # 更新像素
                pixels[j, i] = (new_r, new_g, new_b)
                
                # 记录嵌入信息（前50个）
                if len(embedding_log) < 50:
                    embedding_log.append({
                        'index': data_index - 3 if data_index >= 3 else 0,
                        'position': (j, i),
                        'old_value': (r, g, b),
                        'new_value': (new_r, new_g, new_b),
                        'bits': binary_secret[data_index-3:data_index] if data_index >= 3 else binary_secret[:data_index]
                    })
        
        # 保存隐写图像
        self.stego_image.save(output_path)
        
        print(f"嵌入完成! 使用了 {data_index} 个比特")
        print(f"隐写图像已保存为: {output_path}")
        return embedding_log
    
    def decode(self, image_path):
        """从图像中提取秘密信息"""
        # 读取图像
        stego_image = Image.open(image_path)
        
        # 转换为RGB模式
        if stego_image.mode != 'RGB':
            stego_image = stego_image.convert('RGB')
        
        # 获取图像尺寸
        width, height = stego_image.size
        pixels = stego_image.load()
        
        # 提取过程
        binary_data = ""
        extraction_log = []
        
        print("开始提取信息...")
        for i in range(height):
            for j in range(width):
                # 获取当前像素值
                r, g, b = pixels[j, i]
                
                # 从红色通道提取
                bit_r = r & 1
                binary_data += str(bit_r)
                
                # 从绿色通道提取
                bit_g = g & 1
                binary_data += str(bit_g)
                
                # 从蓝色通道提取
                bit_b = b & 1
                binary_data += str(bit_b)
                
                # 记录提取信息（前50个）
                if len(extraction_log) < 50:
                    extraction_log.append({
                        'index': len(binary_data) - 3,
                        'position': (j, i),
                        'pixel_value': (r, g, b),
                        'extracted_bits': f"{bit_r}{bit_g}{bit_b}"
                    })
                
                # 检查终止标记
                if len(binary_data) >= 16 and binary_data[-16:] == '1111111111111110':
                    # 移除终止标记并返回
                    binary_data = binary_data[:-16]
                    extracted_text = self.binary_to_text(binary_data)
                    print(f"提取完成! 共提取 {len(binary_data)} 比特")
                    return extracted_text, extraction_log
        
        # 如果没有找到终止标记，返回所有提取的数据
        extracted_text = self.binary_to_text(binary_data)
        print(f"提取完成! 共提取 {len(binary_data)} 比特 (未找到终止标记)")
        return extracted_text, extraction_log

    def print_embedding_details(self, embedding_log):
        """打印嵌入详细信息"""
        print("\n=== 嵌入过程详情 (前15个像素) ===")
        print("索引\t位置\t原像素值\t\t新像素值\t\t嵌入比特")
        print("-" * 80)
        for i, log in enumerate(embedding_log[:15]):
            pos = log['position']
            old_val = log['old_value']
            new_val = log['new_value']
            print(f"{log['index']}\t({pos[0]},{pos[1]})\t{old_val}\t{new_val}\t{log['bits']}")

    def print_extraction_details(self, extraction_log):
        """打印提取详细信息"""
        print("\n=== 提取过程详情 (前15个像素) ===")
        print("索引\t位置\t像素值\t\t提取比特")
        print("-" * 60)
        for log in extraction_log[:15]:
            pos = log['position']
            pixel_val = log['pixel_value']
            print(f"{log['index']}\t({pos[0]},{pos[1]})\t{pixel_val}\t{log['extracted_bits']}")

class Steganalysis:
    def __init__(self):
        pass
    
    def chi_square_test(self, image_path):
        """使用卡方分析检测LSB隐写"""
        # 读取图像
        image = Image.open(image_path)
        if image.mode != 'L':
            image = image.convert('L')  # 转换为灰度图
        
        width, height = image.size
        pixels = list(image.getdata())
        
        # 计算像素值频率
        hist = [0] * 256
        for pixel in pixels:
            hist[pixel] += 1
        
        # 计算卡方值
        chi_square = 0
        valid_pairs = 0
        
        for i in range(0, 255, 2):
            # 预期频率 (2i和2i+1的值应该相似)
            expected = (hist[i] + hist[i+1]) / 2
            
            if expected > 0:
                # 观察频率
                observed = hist[i]
                
                # 卡方计算
                chi_square += ((observed - expected) ** 2) / expected
                valid_pairs += 1
        
        # 计算p值 (使用近似计算)
        if valid_pairs > 0:
            # 使用Gamma函数近似计算卡方分布的累积分布函数
            p_value = self.approximate_chi2_cdf(chi_square, valid_pairs - 1)
        else:
            p_value = 1.0
        
        return float(chi_square), float(p_value)
    
    def approximate_chi2_cdf(self, x, k):
        """近似计算卡方分布的累积分布函数"""
        # 使用不完全Gamma函数近似
        if x <= 0:
            return 0.0
        
        # 简化近似计算
        if k == 1:
            return math.erf(math.sqrt(x/2))
        else:
            # 使用Gamma函数近似
            term = math.exp(-x/2) * (x/2) ** (k/2)
            gamma = math.gamma(k/2 + 1) if k/2 == int(k/2) else math.sqrt(math.pi) * math.gamma(k/2 + 0.5) / math.gamma(k/2 + 1)
            return min(1.0, term / gamma)
    
    def analyze_image(self, image_path):
        """分析图像是否包含隐写信息"""
        chi_square, p_value = self.chi_square_test(image_path)
        
        # 判断结果
        if p_value < 0.01:
            result = "极有可能包含隐写信息"
            confidence = "非常高"
        elif p_value < 0.05:
            result = "很可能包含隐写信息"
            confidence = "高"
        elif p_value < 0.1:
            result = "可能包含隐写信息"
            confidence = "中等"
        else:
            result = "可能不包含隐写信息"
            confidence = "低"
        
        return {
            'chi_square': chi_square,
            'p_value': p_value,
            'result': result,
            'confidence': confidence
        }

def create_text_visualization(embedding_log, extraction_log, secret_text):
    """创建文本可视化"""
    print("\n" + "="*70)
    print("LSB隐写系统 - 文本可视化")
    print("-"*70)
    
    # 显示秘密信息
    print(f"\n秘密信息: {secret_text}")
    binary_secret = ''.join(format(ord(i), '08b') for i in secret_text)
    print(f"二进制表示: {binary_secret}")
    print(f"信息长度: {len(secret_text)} 字符, {len(binary_secret)} 比特")
    
    # 显示嵌入过程
    if embedding_log:
        print(f"\n嵌入过程 (显示前{len(embedding_log)}个像素):")
        all_bits = ''.join(log['bits'] for log in embedding_log)
        print(f"嵌入比特序列: {all_bits}")
    
    # 显示提取过程
    if extraction_log:
        print(f"\n提取过程 (显示前{len(extraction_log)}个像素):")
        all_bits = ''.join(log['extracted_bits'] for log in extraction_log)
        print(f"提取比特序列: {all_bits}")
    
    print("\n" + "-"*50)
    print("LSB隐写原理:")
    print("- 每个像素的RGB值都有8位(0-255)")
    print("- 最低有效位(LSB)对人眼几乎不可见")
    print("- 将秘密信息编码到LSB中")
    print("- 统计分析可以检测LSB异常模式")

def demonstrate_lsb_effect():
    """演示LSB效果"""
    print("\n" + "="*60)
    print("LSB替换效果演示")
    print("="*60)
    
    # 演示像素值变化
    demo_values = [100, 150, 200, 255]
    
    print("像素值LSB替换示例:")
    print("原值\t二进制\t\t操作\t新值\t二进制\t\t变化")
    print("-" * 80)
    
    for value in demo_values:
        binary_old = format(value, '08b')
        
        # 嵌入0
        new_0 = (value & 0xFE) | 0
        binary_new_0 = format(new_0, '08b')
        change_0 = new_0 - value
        
        # 嵌入1
        new_1 = (value & 0xFE) | 1
        binary_new_1 = format(new_1, '08b')
        change_1 = new_1 - value
        
        print(f"{value}\t{binary_old}\t嵌入0\t{new_0}\t{binary_new_0}\t{change_0}")
        print(f"{value}\t{binary_old}\t嵌入1\t{new_1}\t{binary_new_1}\t{change_1}")
        print()

def calculate_capacity(image_path):
    """计算图像隐写容量"""
    try:
        image = Image.open(image_path)
        width, height = image.size
        capacity_bits = width * height * 3  # 3 channels
        capacity_bytes = capacity_bits // 8
        return capacity_bits, capacity_bytes
    except:
        return 0, 0

def main():
    # 创建隐写对象
    lsb = LSBSteganography()
    
    # 创建隐写分析对象
    analyzer = Steganalysis()
    
    print("=== LSB图像隐写系统 (纯Python实现) ===")
    print("使用PIL库，无需OpenCV、matplotlib、scipy")
    
    while True:
        print("\n" + "="*50)
        print("1. 信息嵌入")
        print("2. 信息提取") 
        print("3. 隐写分析")
        print("4. 完整演示")
        print("5. LSB效果演示")
        print("6. 计算容量")
        print("7. 退出")
        
        choice = input("请选择功能 (1-7): ").strip()
        
        if choice == "1":
            # 信息嵌入
            image_path = input("输入封面图像路径 (回车创建测试图像): ").strip()
            if not image_path:
                image_path = "cover_image.png"
            
            secret_text = input("输入要隐藏的秘密信息: ").strip()
            if not secret_text:
                secret_text = "这是一个通过LSB隐藏的秘密信息！Hello World!"
            
            output_path = "stego_image.png"
            
            try:
                embedding_log = lsb.encode(image_path, secret_text, output_path)
                lsb.print_embedding_details(embedding_log)
                
                # 显示容量信息
                capacity_bits, capacity_bytes = calculate_capacity(image_path)
                print(f"\n图像容量: {capacity_bytes} 字节 ({capacity_bits} 比特)")
                print(f"使用容量: {len(secret_text)} 字符")
                
            except Exception as e:
                print(f"错误: {e}")
        
        elif choice == "2":
            # 信息提取
            image_path = input("输入隐写图像路径: ").strip()
            if not image_path:
                image_path = "stego_image.png"
            
            try:
                extracted_message, extraction_log = lsb.decode(image_path)
                print(f"\n提取的秘密信息: {extracted_message}")
                lsb.print_extraction_details(extraction_log)
            except Exception as e:
                print(f"错误: {e}")
        
        elif choice == "3":
            # 隐写分析
            image_path = input("输入要分析的图像路径: ").strip()
            if not image_path:
                image_path = "stego_image.png"
            
            try:
                print("正在进行隐写分析...")
                analysis_result = analyzer.analyze_image(image_path)
                
                print("\n=== 隐写分析结果 ===")
                print(f"卡方统计量: {analysis_result['chi_square']:.4f}")
                print(f"P值: {analysis_result['p_value']:.4f}")
                print(f"检测结果: {analysis_result['result']}")
                print(f"置信度: {analysis_result['confidence']}")
                
                # 解释结果
                if analysis_result['p_value'] < 0.05:
                    print("\n解释: P值 < 0.05，表明图像很可能使用了LSB隐写")
                    print("LSB隐写会破坏像素值的自然统计分布")
                else:
                    print("\n解释: P值 >= 0.05，没有足够证据表明使用了LSB隐写")
                    print("图像的像素值分布看起来是自然的")
                    
            except Exception as e:
                print(f"错误: {e}")
                
        elif choice == "4":
            # 完整演示
            print("\n=== 完整演示模式 ===")
            
            # 嵌入演示
            secret_message = "LSB隐写演示! 秘密: 12345 ABCDE 你好!"
            cover_path = "demo_cover.png"
            
            print("1. 创建测试图像并嵌入信息...")
            try:
                embedding_log = lsb.encode(cover_path, secret_message, "demo_stego.png")
                print(f"秘密信息: {secret_message}")
                
                # 提取演示
                print("\n2. 从隐写图像中提取信息...")
                extracted_message, extraction_log = lsb.decode("demo_stego.png")
                print(f"提取的信息: {extracted_message}")
                
                # 验证
                if secret_message == extracted_message:
                    print("✓ 嵌入和提取成功！")
                else:
                    print("✗ 嵌入提取过程有误")
                
                # 隐写分析
                print("\n3. 对隐写图像进行分析...")
                analysis_result = analyzer.analyze_image("demo_stego.png")
                print(f"分析结果: {analysis_result['result']} (P值: {analysis_result['p_value']:.4f})")
                
                # 对原始图像分析
                print("\n4. 对原始图像进行分析...")
                original_analysis = analyzer.analyze_image(cover_path)
                print(f"分析结果: {original_analysis['result']} (P值: {original_analysis['p_value']:.4f})")
                
                # 创建文本可视化
                create_text_visualization(embedding_log, extraction_log, secret_message)
                
            except Exception as e:
                print(f"演示过程中出错: {e}")
        
        elif choice == "5":
            # LSB效果演示
            demonstrate_lsb_effect()
            
        elif choice == "6":
            # 计算容量
            image_path = input("输入图像路径: ").strip()
            if not image_path:
                image_path = "cover_image.png"
            
            capacity_bits, capacity_bytes = calculate_capacity(image_path)
            if capacity_bits > 0:
                print(f"\n图像: {image_path}")
                print(f"容量: {capacity_bytes} 字节 ({capacity_bits} 比特)")
                print(f"大约可隐藏: {capacity_bytes} 个ASCII字符")
            else:
                print("无法读取图像文件")
                
        elif choice == "7":
            print("退出系统")
            break
        
        else:
            print("无效选择，请重新输入")

if __name__ == "__main__":
    main()