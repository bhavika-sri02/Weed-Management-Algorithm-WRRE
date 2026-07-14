'''
This python program is an extension of the WRRE App.

It has the provision for uploading multiple images and get the result in the form of 
a table that can also be exported to CSV format for further processing.

It was run on all the images used as sample in our research paper : https://link.springer.com/article/10.1007/s13198-026-03333-6
The results have been saved as "sample_result.csv"

'''

import cv2
import numpy as np
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import matplotlib.pyplot as plt
import csv

# ------------------ Step 1: Weed Percentage from Image ------------------ #
def calculate_weed_percentage(image_path):
    image = cv2.imread(image_path)
    if image is None:
        return None

    image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    hsv = cv2.cvtColor(image, cv2.COLOR_RGB2HSV)

    lower_green = np.array([35, 40, 40])
    upper_green = np.array([70, 255, 255])
    mask = cv2.inRange(hsv, lower_green, upper_green)

    binary_dataset = (mask == 0).astype(int)
    total_pixels = binary_dataset.size
    weed_pixels = np.sum(binary_dataset == 0)
    weed_percentage = (weed_pixels / total_pixels) * 100

    # Save for visualization
    visual_mask = (binary_dataset * 255).astype(np.uint8)
    return weed_percentage, image, visual_mask

# ------------------ Step 2: WRRE Decision Engine ------------------ #
def wrre_full_recommendation(
    weed_percentage,
    crop_type=None,
    weather=None,
    soil_moisture=None
):
    if 0 <= weed_percentage <= 30:
        weed_class = "A"
        base_technique = "Manual/Robot Hoeing"
        description = "Manual weeding using hand tools or robots in sparse weed zones."
    elif 30 < weed_percentage <= 50:
        weed_class = "B"
        base_technique = "Mechanical/Tractor Hoeing"
        description = "Use of small/medium-sized machines to remove moderate weed density."
    elif 50 < weed_percentage <= 80:
        weed_class = "C"
        base_technique = "Tractor Hoeing + Spot Spraying"
        description = "Combined mechanical weeding and spot herbicide application for high-density patches."
    elif 80 < weed_percentage <= 100:
        weed_class = "D"
        base_technique = "Chemical/Broadcast Spraying"
        description = "Use of broadcast spraying to treat heavy infestations rapidly."
    else:
        return {
            "class": "Invalid",
            "technique": "Error",
            "description": "Weed percentage must be between 0 and 100.",
            "cost": "N/A"
        }

    # Cost Calculation
    chem = 357
    mech = 2317
    man = 1206
    mech_chem = 450

    if weather and weather.lower() in ["rainy", "stormy", "foggy"]:
        return {
            "class": weed_class,
            "technique": "Delay Operation",
            "description": "Unsafe weather conditions for weed control. Postpone action.", 
            "cost": "--"
        }

    if soil_moisture and soil_moisture.lower() == "high":
        return {
            "class": weed_class,
            "technique": "Delay Operation",
            "description": "Soil too wet — defer mechanical or chemical methods until conditions improve.",
            "cost": "--"
        }

    if crop_type and crop_type.lower() == "organic" and weed_class in ["C", "D"]:
        return {
            "class": weed_class,
            "technique": "Mechanical Hoeing Only",
            "description":  "Chemical methods avoided for organic crops — use mechanical methods instead.",
            "cost":  mech * weed_percentage / 100.0
        }
       
    if 0.0 <= weed_percentage < 30.0:
        cimg = man * weed_percentage / 100.0
    elif 30.0 <= weed_percentage < 50.0:
        cimg = mech * weed_percentage / 100.0
    elif 50.0 <= weed_percentage < 80.0:
        cimg = mech_chem * weed_percentage / 100.0
    elif weed_percentage >= 80.0:
        cimg = chem * weed_percentage / 100.0
    else:
        cimg = 0

    return {
        "class": weed_class,
        "technique": base_technique,
        "description": description,
        "cost": round(cimg, 2)
    }

# ------------------ Step 3: GUI App (Multi-image support + CSV Export) ------------------ #
def run_gui():
    def browse_images():
        file_paths = filedialog.askopenfilenames(filetypes=[("Image Files", "*.jpg *.png *.jpeg")])
        if file_paths:
            process_images(file_paths)

    def process_images(file_paths):
        results.clear()
        for file_path in file_paths:
            result = calculate_weed_percentage(file_path)
            if result is None:
                continue
            weed_percentage, img_rgb, visual_mask = result

            decision = wrre_decision_engine(
                weed_percentage,
                weather=weather_var.get(),
                soil_moisture=soil_var.get(),
            )

            results.append({
                "Image": file_path.split("/")[-1],
                "Weed %": decision["Weed Percentage"],
                "Class": decision["Category"],
                "Technique": decision["Technique"],
                "Categorized Cost (€)": decision["Categorized Cost (€)"]["Total"],
                "Uncategorized Cost (€)": decision["Uncategorized Cost (€)"]["Total"],
                "Decision": decision["Decision"],
                "Reason(s)": "; ".join(decision["Reason(s)"])
            })
        update_table()

    def update_table():
        for row in tree.get_children():
            tree.delete(row)
        for res in results:
            tree.insert("", "end", values=(
                res["Image"], res["Weed %"], res["Class"], res["Technique"],
                res["Categorized Cost (€)"], res["Uncategorized Cost (€)"],
                res["Decision"], res["Reason(s)"]
            ))

    def export_csv():
        if not results:
            messagebox.showwarning("No Data", "No results to export!")
            return
        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv")]
        )
        if file_path:
            with open(file_path, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=results[0].keys())
                writer.writeheader()
                writer.writerows(results)
            messagebox.showinfo("Export Successful", f"Results saved to {file_path}")

    # GUI Window
    root = tk.Tk()
    root.title("WRRE: Weed Detection & Recommendation (Multi-Image)")
    root.geometry("1150x650")
    root.config(bg="#eef")

    # Controls
    tk.Button(root, text="Browse Images", command=browse_images, bg="#2196F3", fg="white").pack(pady=5)
    tk.Button(root, text="Export to CSV", command=export_csv, bg="#4CAF50", fg="white").pack(pady=5)

    crop_var = tk.StringVar(value="Conventional")
    weather_var = tk.StringVar(value="Clear")
    soil_var = tk.StringVar(value="Low")

    def dropdown(label, options, var):
        frame = tk.Frame(root, bg="#eef")
        frame.pack(pady=2)
        tk.Label(frame, text=label, bg="#eef").pack(side="left", padx=5)
        ttk.Combobox(frame, values=options, textvariable=var, state="readonly").pack(side="left")

    dropdown("Crop Type:", ["Conventional", "Organic"], crop_var)
    dropdown("Weather:", ["Clear", "Rainy", "Stormy", "Foggy"], weather_var)
    dropdown("Soil Moisture:", ["Low", "High"], soil_var)

    # Table
    cols = ("Image", "Weed %", "Class", "Technique", "Categorized Cost (€)",
            "Uncategorized Cost (€)", "Decision", "Reason(s)")
    tree = ttk.Treeview(root, columns=cols, show="headings", height=15)
    for col in cols:
        tree.heading(col, text=col)
        tree.column(col, width=140, anchor="center")
    tree.pack(pady=10, fill="both", expand=True)

    global results
    results = []

    root.mainloop()


def wrre_decision_engine(
    weed_percentage,
    weather=None,
    soil_moisture=None
):
    # === 1. Categorized Technique & Cost ===
    if 0 <= weed_percentage < 30:
        category = "A"
        technique = "Manual/Robot Hoeing"
        cost = {"Labor": 831, "Machinery": 375, "Herbicides": 0, "Total": 1206}
    elif 30 <= weed_percentage < 50:
        category = "B"
        technique = "Mechanical/Tractor Hoeing"
        cost = {"Labor": 2230, "Machinery": 87, "Herbicides": 0, "Total": 2317}
    elif 50 <= weed_percentage < 80:
        category = "C"
        technique = "Tractor Hoeing + Spot Spraying"
        cost = {"Labor": 36, "Machinery": 375, "Herbicides": 39, "Total": 450}
    elif 80 <= weed_percentage <= 100:
        category = "D"
        technique = "Broadcast Spraying"
        cost = {"Labor": 18, "Machinery": 24, "Herbicides": 315, "Total": 357}
    else:
        return {"status": "Invalid", "reason": "Weed percentage must be 0–100"}

    # === 2. Weighted Average Cost ===
    costs_table = {
        "BS": {"Labor": 18, "Machinery": 24, "Herbicides": 315, "Total": 357},
        "TH+HH": {"Labor": 2230, "Machinery": 87, "Herbicides": 0, "Total": 2317}
    }

    uncategorized_cost = {
        k: (weed_percentage / 100) * costs_table["BS"][k] +
           (1 - weed_percentage / 100) * costs_table["TH+HH"][k]
        for k in ["Labor", "Machinery", "Herbicides"]
    }
    uncategorized_cost["Total"] = sum(uncategorized_cost.values())

    # === 3. Decision Conditions ===
    decision = "Apply Now"
    reason = []

    if weather and weather.lower() in ["rainy", "stormy", "foggy"]:
        decision = "Delay"
        reason.append("Unsafe weather conditions")
    if soil_moisture and soil_moisture.lower() == "high":
        decision = "Delay"
        reason.append("Soil too wet")

    return {
        "Weed Percentage": round(weed_percentage, 2),
        "Category": category,
        "Technique": technique,
        "Categorized Cost (€)": cost,
        "Uncategorized Cost (€)": {k: round(v, 2) for k, v in uncategorized_cost.items()},
        "Decision": decision,
        "Reason(s)": reason if reason else ["Conditions acceptable"]
    }

# ------------------ Run App ------------------ #
run_gui()
