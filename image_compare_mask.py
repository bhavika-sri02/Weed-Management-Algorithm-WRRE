'''
In this python program, the ground truth mask and the predicted masks were 
compared against each other to get various evaluation metrics to 
check the effectiveness of the proposed model.

The annotated image highlights the weed regions with clear contours, while
the predicted mask effectively captures most of the weed structure despite 
minor background noise. 

The model resulted in an accuracy of 91.20%, precision of 94.12%, and recall of 85.41%,
indicating that it can reliably identify weed pixels with minimal false positives or 
negatives. Furthermore, the F1-score of 89.55% and IoU of 81.08% confirm a 
strong overlap between the predicted and annotated masks, demonstrating 
that the segmentation approach delivers highly consistent 
and robust weed detection results.
'''

import cv2
import numpy as np
import matplotlib.pyplot as plt
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, jaccard_score

# ************************************************************************

# To create predicted binary mask

def create_predicted_mask(image_path, save_path):
    image = cv2.imread(image_path)
    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

    # Define green color range (adjust if needed)
    lower_green = np.array([25, 40, 40])
    upper_green = np.array([85, 255, 255])

    mask = cv2.inRange(hsv, lower_green, upper_green)
    _, binary_mask = cv2.threshold(mask, 127, 255, cv2.THRESH_BINARY)
    binary_mask = cv2.bitwise_not(binary_mask)

    cv2.imwrite(save_path, binary_mask)
    return image_rgb, binary_mask

# ************************************************************************

# To create ground truth mask 

def create_gt_mask(image_path, save_path):
    annotated_img = cv2.imread(image_path)
    annotated_rgb = cv2.cvtColor(annotated_img, cv2.COLOR_BGR2RGB)
    gray = cv2.cvtColor(annotated_img, cv2.COLOR_BGR2GRAY)

    _, binary_mask = cv2.threshold(gray, 50, 255, cv2.THRESH_BINARY)
    contours, _ = cv2.findContours(binary_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    filled_mask = np.zeros_like(gray)
    cv2.drawContours(filled_mask, contours, -1, (255), thickness=cv2.FILLED)

    inverted_mask = cv2.bitwise_not(filled_mask)
    cv2.imwrite(save_path, inverted_mask)
    return annotated_rgb, inverted_mask

# ************************************************************************

# To evaluate masks and get the metrics after comparision

def evaluate_masks(gt_path, pred_path):
    gt = cv2.imread(gt_path, cv2.IMREAD_GRAYSCALE)
    pred = cv2.imread(pred_path, cv2.IMREAD_GRAYSCALE)

    if gt.shape != pred.shape:
        pred = cv2.resize(pred, (gt.shape[1], gt.shape[0]), interpolation=cv2.INTER_NEAREST)

    gt_bin = (gt > 127).astype(np.uint8).flatten()
    pred_bin = (pred > 127).astype(np.uint8).flatten()

    acc = accuracy_score(gt_bin, pred_bin)
    prec = precision_score(gt_bin, pred_bin)
    rec = recall_score(gt_bin, pred_bin)
    f1 = f1_score(gt_bin, pred_bin)
    iou = jaccard_score(gt_bin, pred_bin)

    return acc, prec, rec, f1, iou

# ************************************************************************

# Main Pipeline 

if __name__ == "__main__":

    input_img = r"samples\weed_1.jpg"         # Original field image
    annotated_img = r"samples\sample_weed_1_annotated.png"         # Annotated ground truth

    pred_mask_path = "weed_1_gen_mask.png"
    gt_mask_path = "weed_1_ann_mask.png"

    orig_img, pred_mask = create_predicted_mask(input_img, pred_mask_path)
    ann_img, gt_mask = create_gt_mask(annotated_img, gt_mask_path)

    acc, prec, rec, f1, iou = evaluate_masks(gt_mask_path, pred_mask_path)

    # Plot images
    fig, axs = plt.subplots(1, 3, figsize=(15, 6))

    axs[0].imshow(orig_img)
    axs[0].set_title("Original Image")
    axs[0].axis("on")

    axs[1].imshow(ann_img)
    axs[1].set_title("Annotated Image")
    axs[1].axis("on")

    axs[2].imshow(pred_mask, cmap="gray")
    axs[2].set_title("Predicted Binary Mask")
    axs[2].axis("on")

    # Metrics diplaying how accurate the prediction was
    # It shows after comparing generated binary mask with manually annotated mask
    metrics_text = (
        f"Accuracy : {acc:.4f}\n"
        f"Precision: {prec:.4f}\n"
        f"Recall   : {rec:.4f}\n"
        f"F1 Score : {f1:.4f}\n"
        f"IoU      : {iou:.4f}"
    )
    axs[2].set_xlabel(metrics_text, fontsize=10, labelpad=10)

    plt.tight_layout()
    plt.show()
