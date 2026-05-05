def merge_lines(input_text):
    # 将多行文本按换行符拆分为列表，去掉多余空格并过滤掉空行
    lines = [line.strip().replace('；', '') for line in input_text.strip().split('\n') if line.strip()]
    # 使用顿号连接列表中的每一项
    merged_text = '、'.join(lines)
    return merged_text

# 输入多行文本
input_text = """
水泥基材料化学外加剂；

水泥基材料流变学；

水泥基材料静/动态力学性能；

水泥基材料耐久性；

新型胶凝材料；

绿色建材；
"""

# 调用函数并输出结果
output_text = merge_lines(input_text)
print(output_text)
