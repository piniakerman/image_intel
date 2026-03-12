"""
analyzer.py - מנוע ניתוח דפוסים ואנומליות
צוות 2, זוג B
"""

import math
from datetime import datetime


def calculate_distance(lat1, lon1, lat2, lon2):
    """מחשבת מרחק בקילומטרים בין שתי נקודות גאוגרפיות (נוסחת Haversine)."""
    R = 6371  # רדיוס כדור הארץ בק"מ
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)

    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c


def analyze_anomalies(images_data):
    """
    מנתח את רשימת התמונות ומחזיר רשימת אזהרות (Alerts) על סמך דפוסים חשודים.
    """
    alerts = []

    # סינון תמונות ללא תאריך או GPS ומיון כרונולוגי
    valid_data = [img for img in images_data if img.get('has_gps') and img.get('datetime')]
    sorted_data = sorted(valid_data, key=lambda x: x['datetime'])

    for i in range(1, len(sorted_data)):
        prev = sorted_data[i - 1]
        curr = sorted_data[i]

        # 1. חישוב מהירות (זיהוי קפיצות מיקום בלתי אפשריות)
        dist = calculate_distance(prev['latitude'], prev['longitude'], curr['latitude'], curr['longitude'])

        fmt = "%Y-%m-%d %H:%M:%S"
        t1 = datetime.strptime(prev['datetime'], fmt)
        t2 = datetime.strptime(curr['datetime'], fmt)
        time_diff_hours = (t2 - t1).total_seconds() / 3600

        if time_diff_hours > 0:
            speed = dist / time_diff_hours
            if speed > 150:  # מהירות מעל 150 קמ"ש
                alerts.append({
                    "type": "High Speed",
                    "severity": "High",
                    "message": f"Suspicious movement: {speed:.0f} km/h between {prev['filename']} and {curr['filename']}."
                })

        # 2. החלפת מכשירים באותו מקום (יכול להעיד על מפגש או על זיוף Metadata)
        if dist < 0.1 and time_diff_hours < 0.5:  # מרחק קטן מ-100 מטר, פחות מחצי שעה
            prev_device = f"{prev.get('camera_make', '')} {prev.get('camera_model', '')}".strip()
            curr_device = f"{curr.get('camera_make', '')} {curr.get('camera_model', '')}".strip()

            if prev_device != curr_device and prev_device != "" and curr_device != "":
                alerts.append({
                    "type": "Device Change",
                    "severity": "Medium",
                    "message": f"Multiple devices ({prev_device}, {curr_device}) detected at the same location within minutes."
                })

    return alerts


if __name__ == "__main__":
    test_data = [
        # דוגמה למהירות חריגה
        {"filename": "img1.jpg", "latitude": 32.0853, "longitude": 34.7818, "has_gps": True,
         "datetime": "2025-01-12 08:00:00", "camera_make": "Apple", "camera_model": "iPhone 15"},
        {"filename": "img2.jpg", "latitude": 31.0461, "longitude": 34.8516, "has_gps": True,
         "datetime": "2025-01-12 08:10:00", "camera_make": "Apple", "camera_model": "iPhone 15"},
        # דוגמה להחלפת מכשיר במפגש
        {"filename": "img3.jpg", "latitude": 31.0462, "longitude": 34.8517, "has_gps": True,
         "datetime": "2025-01-12 08:15:00", "camera_make": "Samsung", "camera_model": "Galaxy S23"}
    ]

    print("Running Analyzer...")
    results = analyze_anomalies(test_data)
    for res in results:
        print(f"[{res['severity']}] {res['type']}: {res['message']}")