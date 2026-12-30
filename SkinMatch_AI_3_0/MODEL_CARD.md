# 技术说明 / Model card
YuNet 人脸检测和五点定位，按双眼对齐。五个椭圆区域采样，泛红指数为 OpenCV 8-bit Lab 中 3 × mean[(a−128)−0.30(b−128)] + 12，分区截断到 0–100 后等权平均。局部红色对比经高斯滤波和连通域形状过滤得到候选点。无法区分痘印、炎症、胎记或准确统计闭口。肤色、相机、光线、角度均可影响结果。
YuNet detects faces and eye alignment. Five elliptical samples estimate relative redness with the formula above. Local colour contrast and connected components flag possible spots. Marks and other features may be misclassified. Closed comedones may be missed. No clinical validation across skin tones, lighting or cameras.

3A 相较所选基准增加 5、15、25 分分别提醒轻、中、高。3B 减少率为 (原数量−现数量)/原数量。至少 56 天、3 个不同日期、基准 ≥5 且减少率 <20% 提示改善有限。基线为零时不显示百分比。两条路径独立，无自动加药。所有数值为原型规则，未通过医学验证。
3A alerts at +5/+15/+25. 3B flags under 20% reduction after 56 days, 3 unique comparable days and at least 5 baseline candidates. Zero baseline gives no percentage. These are design choices, not clinical cutoffs. No diagnosis or automated dosing.
3D 采用标准网格，固定设备示例不参与评分。/ Generic mesh with interpolated photo zones. Fixed sensor examples are never scored.

Assets / 资源
- Google MediaPipe canonical_face_model.obj, Apache 2.0 (LICENSE-Mediapipe.txt), unchanged file renamed face.obj. Rendering adds eye and mouth details and colours. https://github.com/google-ai-edge/mediapipe/tree/master/mediapipe/modules/face_geometry/data
- OpenCV Zoo face_detection_yunet_2023mar.onnx, MIT (LICENSE-YuNet.txt), renamed face.onnx. https://github.com/opencv/opencv_zoo/tree/main/models/face_detection_yunet
