import datetime
def check_new_badges(app_core):
    total_done = sum(1 for t in app_core.tasks if t.is_done)
    high_pio_done = sum(1 for t in app_core.tasks if t.task_pio == 'بالا' and t.is_done)
    today_str = str(datetime.date.today())
    today_total = sum(1 for t in app_core.tasks if t.task_date == today_str)
    today_done = sum(1 for t in app_core.tasks if t.is_done and t.task_date == today_str)
    perfect_day = today_total > 0 and today_done == today_total
    badge_list = [
        {"id": 0, "name": "اولین قدم", "icon_dir": "assets/badge1", "category": "progress", "condition": total_done >= 1},
        {"id": 1, "name": "هفت روزه", "icon_dir": "assets/badge2", "category": "streak", "condition": app_core.streak_count >= 7},
        {"id": 2, "name": "خط شکن", "icon_dir": "assets/badge3", "category": "streak", "condition": app_core.streak_count >= 30},
        {"id": 3, "name": "هزار قدم", "icon_dir": "assets/badge4", "category": "xp", "condition": app_core.xp >= 1000},
        {"id": 4, "name": "ده هزار XP", "icon_dir": "assets/badge5", "category": "xp", "condition": app_core.xp >=10000},
        {"id": 5, "name": "دست به کار", "icon_dir": "icon_dir", "category": "progress", "condition": total_done >= 10},
        {"id": 6, "name": "سخت‌کوش", "icon_dir": "icon_dir", "category": "priority", "condition": high_pio_done >= 10},
        {"id": 7, "name": "پرکار", "icon_dir": "icon_dir", "category": "progress", "condition": today_done >= 25},
        {"id": 8, "name": "پنجاه‌تایی", "icon_dir": "icon_dir", "category": "tasks", "condition": total_done >= 50},
        {"id": 9, "name": "کمال‌گرا", "icon_dir": "icon_dir", "category": "tasks", "condition": perfect_day},
    ]
    newly_unlocked = []
    for badge in badge_list:
        if badge["condition"] and badge['id'] not in app_core.unlocked_badges:
            app_core.unlocked_badges.append(badge['id'])
            newly_unlocked.append(badge)
    if newly_unlocked:
        app_core.save_task_to_json()
    return badge_list, newly_unlocked