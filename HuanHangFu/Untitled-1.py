def count_newlines(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            content = file.read()
            newline_count = content.count('\n') / 2
        print(f"文件中共有 {newline_count} 个换行符。")
        return newline_count
    except FileNotFoundError:
        print("文件未找到，请检查文件路径。")
        return None
    except Exception as e:
        print(f"发生错误: {e}")
        return None

# 替换为你的文件路径
file_path = 'gyr.txt'
count_newlines(file_path)
