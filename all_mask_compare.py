'''
This python program is made to test our algorithm on the dataset taken from Kaggle:
https://www.kaggle.com/datasets/vanthanadevi08/weed-image-classification-dataset

It takes the real images (from 'images') and finds its binary mask (saved in 'pred_masks');
also it takes the manually annotated images (from 'annotate_img') to find its binary mask (saved in 'gt_masks').
Then is compares both of them to find how accurately the generated mask fits the 
annotated mask to prove the effciency of our model.

We have calculated the evaluation metrics like accuracy, precision, recall, f1 score, 
and IoU for each image for further analysis. Histogram of IoU is also made.

The performance evaluation between the annotated ground truth masks and the predicted binary masks yielded 
the following average values for the complete dataset of 910 images : Accuracy = 0.9747, Precision = 0.9259, 
Recall = 0.9370, F1-score = 0.9307, and IoU = 0.8738. 
The results depict how well the model performs in detecting and segmenting weeds.

--> The high accuracy (0.9747) means the predictions mostly match the ground truth, though it 
    may look better than it really is when there are more background pixels than weed pixels. 
--> Precision (0.9259) shows the model rarely mislabels crops or soil as weeds, which 
    helps avoid wasting herbicides and protects the environment. 
--> Recall (0.9370) shows that most weeds are correctly detected, reducing the chance of them 
    competing with crops and lowering yield. 
--> The F1 score (0.9307) highlights a good balance between catching weeds and avoiding false 
    detections, which is important for saving costs and limiting environmental damage.
--> The IoU score of 0.8738 reflects a strong overlap between predicted masks 
    and expert-annotated ground truth, demonstrating the spatial accuracy of segmentation.

'''

import cv2
import numpy as np
import os
import glob
import pandas as pd
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, jaccard_score

#***********************************************************************************************************

# Create Predicted Mask

def create_pred_mask(image_path, save_path=None):
    image = cv2.imread(image_path)
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

    # Green color range (can be adjusted depending on weed type)
    lower_green = np.array([25, 40, 40])
    upper_green = np.array([85, 255, 255])

    mask = cv2.inRange(hsv, lower_green, upper_green)
    _, binary_mask = cv2.threshold(mask, 127, 255, cv2.THRESH_BINARY)

    if save_path:
        cv2.imwrite(save_path, binary_mask)

    return binary_mask

#***********************************************************************************************************

# Create Ground Truth Mask 

def create_gt_mask(annotated_path, save_path=None):
    annotated_img = cv2.imread(annotated_path)
    gray = cv2.cvtColor(annotated_img, cv2.COLOR_BGR2GRAY)
    _, binary_mask = cv2.threshold(gray, 50, 255, cv2.THRESH_BINARY)

    contours, _ = cv2.findContours(binary_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    filled_mask = np.zeros_like(gray)
    cv2.drawContours(filled_mask, contours, -1, (255), thickness=cv2.FILLED)

    if save_path:
        cv2.imwrite(save_path, filled_mask)

    return filled_mask

#***********************************************************************************************************

# Evaluate Masks 

def evaluate_masks(gt, pred):
    if gt.shape != pred.shape:
        pred = cv2.resize(pred, (gt.shape[1], gt.shape[0]), interpolation=cv2.INTER_NEAREST)

    gt_bin = (gt > 127).astype(np.uint8).flatten()
    pred_bin = (pred > 127).astype(np.uint8).flatten()

    return {
        "Accuracy": accuracy_score(gt_bin, pred_bin),
        "Precision": precision_score(gt_bin, pred_bin, zero_division=0),
        "Recall": recall_score(gt_bin, pred_bin, zero_division=0),
        "F1": f1_score(gt_bin, pred_bin, zero_division=0),
        "IoU": jaccard_score(gt_bin, pred_bin, zero_division=0)
    }

#***********************************************************************************************************

# Main Processing 

def process_dataset(original_dir, annotated_dir, pred_save_dir="pred_masks", gt_save_dir="gt_masks", save_csv="results.csv"):
    os.makedirs(pred_save_dir, exist_ok=True)
    os.makedirs(gt_save_dir, exist_ok=True)

    results = []

    original_images = sorted(glob.glob(os.path.join(original_dir, "*.jpg")))  
    annotated_images = sorted(glob.glob(os.path.join(annotated_dir, "*.png"))) 

    for orig_path, ann_path in zip(original_images, annotated_images):
        img_name = os.path.splitext(os.path.basename(orig_path))[0]

        # Save paths for masks
        pred_mask_path = os.path.join(pred_save_dir, f"{img_name}_pred.png")
        gt_mask_path = os.path.join(gt_save_dir, f"{img_name}_gt.png")

        # Generate & save masks
        pred_mask = create_pred_mask(orig_path, save_path=pred_mask_path)
        gt_mask = create_gt_mask(ann_path, save_path=gt_mask_path)

        # Evaluate
        metrics = evaluate_masks(gt_mask, pred_mask)
        metrics["Image"] = img_name
        results.append(metrics)

        print(f"{img_name}: Acc={metrics['Accuracy']:.4f}, IoU={metrics['IoU']:.4f}")

    # Save to CSV
    df = pd.DataFrame(results)
    df = df[["Image", "Accuracy", "Precision", "Recall", "F1", "IoU"]]  # reorder
    df.to_csv(save_csv, index=False)

    # Append average row
    avg = df.drop(columns="Image").mean().to_dict()
    avg["Image"] = "Average"
    df = pd.concat([df, pd.DataFrame([avg])], ignore_index=True)

    print("\n📊 Final Metrics Table:")
    print(df)

    return df

#***********************************************************************************************************

# Saves the annotated ground truth masks, predicted masks in folders and metrics as CSV

df_results = process_dataset(
    original_dir="images", 
    annotated_dir="annotate_img", 
    pred_save_dir="pred_masks",              # made everytime it is run
    gt_save_dir="gt_masks",                  # made everytime it is run
    save_csv="weed_detection_results.csv"    # csv file to save final results
)

#***********************************************************************************************************

# To plot the results

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Load results
df = pd.read_csv("weed_detection_results.csv")

# Drop "Average" row if present
df = df[df["Image"] != "Average"]

# Histogram of IoU
plt.figure(figsize=(6,4))
sns.histplot(df["IoU"], bins=10, kde=True)
plt.title("IoU Distribution")
plt.xlabel("IoU")
plt.show()




