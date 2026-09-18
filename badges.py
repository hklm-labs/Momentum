import datetime
import flet as ft
def check_new_badges(app_core):
    total_done = sum(1 for t in app_core.tasks if t.is_done)
    high_pio_done = sum(1 for t in app_core.tasks if t.task_pio == 'بالا' and t.is_done)
    today_str = str(datetime.date.today())
    today_total = sum(1 for t in app_core.tasks if t.task_date == today_str)
    today_done = sum(1 for t in app_core.tasks if t.is_done and t.task_date == today_str)
    perfect_day = today_total > 0 and today_done == today_total
    badge_list = [
        {"id": 0, "name": "اولین قدم", "icon_dir": " /badge1", "category": "progress", "condition": total_done >= 1, "description": "اولین قدم رو برداشتی!"},
        {"id": 1, "name": "هفت روزه", "icon_dir": " /badge2", "category": "streak", "condition": app_core.streak_count >= 7, "description": "هفت روز متوالی! باورنکردنیه"},
        {"id": 2, "name": "خط شکن", "icon_dir": " /badge3", "category": "streak", "condition": app_core.streak_count >= 30, "description": "30 روز پشت سرهم! تو عادی نیستی"},
        {"id": 3, "name": "هزار قدم", "icon_dir": " /badge4", "category": "xp", "condition": app_core.xp >= 1000, "description": "تو به مقام لجند رسیدی fr"},
        {"id": 4, "name": "ده هزار XP", "icon_dir": " /badge5", "category": "xp", "condition": app_core.xp >=10000 , "description": "وای این خیلیه!"},
        {"id": 5, "name": "دست به کار", "icon_dir": "icon_dir", "category": "progress", "condition": total_done >= 10, "description": "ده هزار! این عدد شوخی نیست"},
        {"id": 6, "name": "سخت‌کوش", "icon_dir": "icon_dir", "category": "priority", "condition": high_pio_done >= 10, "description": "داری زندگیت رو میسازی! جلو برو همین طوری"},
        {"id": 7, "name": "پرکار", "icon_dir": "icon_dir", "category": "progress", "condition": today_done >= 25, "description": "این همه کار تو یه روز؟ به خودت یه استراحت بده"},
        {"id": 8, "name": "پنجاه‌تایی", "icon_dir": "icon_dir", "category": "tasks", "condition": total_done >= 50 , "description": "کارت عالیه!"},
        {"id": 9, "name": "کمال‌گرا", "icon_dir": "icon_dir", "category": "tasks", "condition": perfect_day, "description": "داری یه روتین عالی میسازی. تسلیم نشو"},
    ]
    newly_unlocked = []
    for badge in badge_list:
        if badge["condition"] and badge['id'] not in app_core.unlocked_badges:
            app_core.unlocked_badges.append(badge['id'])
            newly_unlocked.append(badge)
    if newly_unlocked:
        app_core.save_task_to_json()
    return badge_list, newly_unlocked
def show_badge(page: ft.Page, badge: dict, is_unlocked: bool):
    icon_path = f"{badge['icon_dir']}" if is_unlocked else f"{badge['icon_dir']}_u"
    status_text = "به دست اومده" if is_unlocked else "قفله"
    txstatus_color = "#FFD700" if is_unlocked else ft.Colors.WHITE
    bgstatus_color = "#3D2E00" if is_unlocked else "#6B6B6B"
    badge_sheet = ft.BottomSheet(
        content = ft.Container(
            border = ft.Border.all(1.5, "#7C4DFF"),
            border_radius = 10,
            gradient=ft.LinearGradient(
                begin=ft.Alignment.TOP_CENTER,
                end=ft.Alignment.BOTTOM_CENTER,
                colors=[
                    "#1A1235",
                    bgstatus_color
                ]
            ),
            expand = True,
            height=230,
            width = 240,
            content = ft.Column(
                expand = True,
                horizontal_alignment = ft.CrossAxisAlignment.CENTER,
                controls = [
                    ft.Container( content= ft.Image(
                        src = f"{icon_path}.png",
                        width = 80,
                        height = 80,
                    ),
                        shape = ft.BoxShape.CIRCLE,
                    ),
                    ft.Text(
                        badge['name'],
                        size=17,
                    ),
                    ft.Text(
                        badge['description'],
                        size= 13.2,
                        max_lines = 1,
                        no_wrap = True,
                        overflow= ft.TextOverflow.ELLIPSIS,
                        margin = 10,
                        rtl = True
                    ),
                    ft.Text(
                        status_text,
                        size=16,
                        color=txstatus_color,
                    ),
                ]
            )
        )
    )
    page.show_dialog(badge_sheet)