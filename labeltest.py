import cv2
import os

# ========= 配置路径 =========
IMAGE_DIR = 'DATA/images'
LABEL_DIR = 'DATA/labels'
OUTPUT_DIR = 'DATA/debug_output'  # 绘制好框的图片存放处

# 如果输出目录不存在则创建
if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)

def draw_yolo_labels():
    # 获取目录下所有的图片文件
    image_files = [f for f in os.listdir(IMAGE_DIR) if f.endswith(('.png', '.jpg', '.jpeg'))]
    
    if not image_files:
        print("未在目录中找到图片文件，请检查路径。")
        return

    for img_name in image_files:
        # 拼接对应的 label 文件路径 (xxx.png -> xxx.txt)
        label_name = os.path.splitext(img_name)[0] + '.txt'
        img_path = os.path.join(IMAGE_DIR, img_name)
        label_path = os.path.join(LABEL_DIR, label_name)

        if not os.path.exists(label_path):
            print(f"跳过: 未找到对应的标注文件 {label_name}")
            continue

        # 读取图片
        image = cv2.imread(img_path)
        h, w, _ = image.shape

        # 读取标注内容
        with open(label_path, 'r') as f:
            lines = f.readlines()

        for line in lines:
            # YOLO 格式: <class_id> <x_center> <y_center> <width> <height>
            parts = line.strip().split()
            if len(parts) != 5:
                continue

            class_id = parts[0]
            # 这里的坐标是 0-1 之间的比例，需要还原为像素
            x_c, y_c, bw, bh = map(float, parts[1:])

            # 计算矩形框的左上角和右下角坐标
            x1 = int((x_c - bw / 2) * w)
            y1 = int((y_c - bh / 2) * h)
            x2 = int((x_c + bw / 2) * w)
            y2 = int((y_c + bh / 2) * h)

            # 在图上画框 (颜色 BGR: 0, 255, 0 是绿色，线条宽度 2)
            cv2.rectangle(image, (x1, y1), (x2, y2), (0, 255, 0), 2)
            
            # 写上类别 ID
            cv2.putText(image, f"ID:{class_id}", (x1, y1 - 5), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

        # 保存结果
        output_path = os.path.join(OUTPUT_DIR, img_name)
        cv2.imwrite(output_path, image)
        print(f"已生成: {output_path}")

if __name__ == "__main__":
    draw_yolo_labels()
    print("\n所有图片处理完毕！请在 DATA/debug_output 目录查看结果。")