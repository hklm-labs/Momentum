import flet as ft
from datetime import timedelta
import datetime
import json
import os
import asyncio
from views.settings_view import settings_view
from views.reports_view import reports_view
from views.overdue_bottom_sheet import overdue_bottom_sheet
from badges import check_new_badges
class Task:
    def __init__(self, task_date,task_time, task_id, task_name, task_pio, task_owner, is_done=False, completed_date=None, repeat=None, next_task_id=None):
        self.task_id = task_id
        self.task_name = task_name
        self.task_date = task_date
        self.task_time = task_time
        self.task_pio = task_pio
        self.task_owner = task_owner
        self.is_done = is_done
        self.completed_date = completed_date
        self.repeat = repeat
        self.next_task_id = next_task_id

class App:
    def load_tasks_from_json(self):
        if os.path.exists(self.file_path):
            try:
                with open(self.file_path, 'r', encoding='utf-8') as json_file:
                    data = json.load(json_file)
                    self.tasks = []
                    for item in data.get('tasks', []):
                        task = Task(
                            task_date=item['task_date'],
                            task_time=item.get('task_time', "ساعتی انتخاب نشده"),
                            task_id=item['task_id'],
                            task_name=item['task_name'],
                            task_pio=item['task_pio'],
                            task_owner=item['task_owner'],
                            is_done=item["is_done"],
                            completed_date=item.get('completed_date'),
                            repeat = item.get("repeat"),
                            next_task_id = item.get("next_task_id")
                        )
                        self.tasks.append(task)
                    self.task_id = data.get('max_id', 0) + 1
                    stats = data.get('user_stats', {})
                    self.unlocked_badges = data.get('unlocked_badges', [])
                    self.earned_badges = data.get('earned_badges', [])
                    self.xp = stats.get('xp', 0)
                    self.daily_xp_earned =  stats.get('daily_xp_earned', 0)
                    self.last_xp_date = stats.get('last_xp_date', "")
                    self.streak_count = stats.get('streak', 0)
                    self.last_done_date = stats.get('last_done_date', "")
            except Exception as e:
                print(f"Error loading the JSON file {e}")

    def save_task_to_json(self):
        try:
            tasks_list = []
            max_id = 0
            for task in self.tasks:
                if task.task_id > max_id:
                    max_id = task.task_id
                tasks_list.append({
                    'task_id': task.task_id,
                    'task_name': task.task_name,
                    'task_pio': task.task_pio,
                    'task_owner': task.task_owner,
                    'is_done': task.is_done,
                    'task_time': task.task_time,
                    'task_date': task.task_date,
                    'completed_date': task.completed_date,
                    'repeat': task.repeat,
                    'next_task_id': task.next_task_id
                })
            final_data = {
                'tasks': tasks_list,
                'max_id': max_id,
                'earned_badges': self.earned_badges,
                'user_stats':{
                    "xp": self.xp,
                    'streak': self.streak_count,
                    'last_done_date': self.last_done_date,
                    'unlocked_badges': self.unlocked_badges,
                    "daily_xp_earned": self.daily_xp_earned,
                    "last_xp_date": self.last_xp_date                }
            }
            with open(self.file_path, 'w', encoding='utf-8') as file:
                json.dump(final_data, file, ensure_ascii=False, indent=4)
        except Exception as e:
            print(f"Error saving the JSON file {e}")

    def __init__(self):
        self.file_path = "tasks.json"
        self.tasks = []
        self.task_id = 1
        self.xp =0
        self.daily_xp_earned = 0
        self.last_xp_date = ""
        self.streak_count = 0
        self.last_done_date = ""
        self.streak_burned = False
        self.earned_badges = []
        self.unlocked_badges = []
        self.load_tasks_from_json()

    def show_tasks(self):
        if not self.tasks:
            print("task list empty!")
            return
        for task in self.tasks:
            task.show()

    def add_task(self, name, pio, owner, date, time, repeat=None):
        new_task = Task(date, time, self.task_id, name, pio, owner, repeat=repeat)
        self.tasks.append(new_task)
        self.task_id += 1
        self.save_task_to_json()
    def spawn_next(self, t):
        if not t.repeat or t.next_task_id:
            return
        new_task = Task(calc_next_date(t.task_date, t.repeat), t.task_time,
                        self.task_id, t.task_name, t.task_pio, t.task_owner,
                        repeat=t.repeat)
        self.tasks.append(new_task)
        t.next_task_id = self.task_id
        self.task_id += 1
    def undo_spawn(self, t):
        if t.next_task_id is None:
            return
        before = len(self.tasks)
        self.tasks = [x for x in self.tasks
                      if not (x.task_id == t.next_task_id and not x.is_done)]
        if len(self.tasks) < before:
            t.next_task_id = None
    def complete_task(self, task_id):
        for task in self.tasks:
            if task.task_id == task_id:
                task.is_done = True
                task.completed_date = str(datetime.date.today())
                self.save_task_to_json()
                new_badges = check_new_badges(self)
                return new_badges
        print("cant find it")

    def delete_task(self, task_id):
        for task in self.tasks:
            if task.task_id == task_id:
                self.tasks.remove(task)
                self.save_task_to_json()

    def clear_tasks(self):
        self.tasks.clear()
        self.task_id = 1
        self.save_task_to_json()

    def update_streak_logic(self, is_done):
        today = datetime.date.today()
        today_str = str(today)
        yesterday_str = today - datetime.timedelta(days=1)

        yesterday = today - datetime.timedelta(days=1)
        yesterday_str = str(yesterday)
        if is_done:
            if self.last_done_date == today_str:
                return
            elif self.last_done_date == yesterday_str:
                self.streak_count += 1
            else:
                self.streak_count = 1
            self.last_done_date = today_str
        else:
            has_other_done_today = any(
                t.is_done and t.completed_date == today_str for t in self.tasks
            )
            if not has_other_done_today:
                self.streak_count = max(0, self.streak_count - 1)
                self.last_done_date = yesterday_str
        self.save_task_to_json()

    def check_and_reset_streak(self):
        today = datetime.date.today()
        today_str = str(today)

        yesterday = today - datetime.timedelta(days=1)
        yesterday_str = str(yesterday)

        if self.last_done_date != "":
            if self.last_done_date != yesterday_str and self.last_done_date != today_str:
                self.streak_count = 0
                self.streak_burned = True
                self.save_task_to_json()
    def get_completed_weekdays(self):
        today = datetime.date.today()
        today_weekday = today.weekday()
        days_since_saturday = (today_weekday - 5) %7
        saturday_of_this_week = today - datetime.timedelta(days=days_since_saturday)
        current_week_dates = []
        for i in range(7):
            date_of_day = saturday_of_this_week + datetime.timedelta(days=i)
            current_week_dates.append(str(date_of_day))
        completed_indexes = set()

        for task in self.tasks:
            if task.is_done and task.task_date in current_week_dates:
                try:
                    task_date_obj = datetime.datetime.strptime(task.task_date, "%Y-%m-%d").date()
                    completed_indexes.add(task_date_obj.weekday())
                except ValueError:
                    continue
        return list(completed_indexes)
    def get_today_completed_count(self):
        today = str(datetime.date.today())
        return sum(1 for t in self.tasks if t.is_done and t.task_date == today)
    def get_today_remaining_count(self):
        today = str(datetime.date.today())
        return sum(1 for t in self.tasks if not t.is_done and t.task_date == today)
    def get_active_streak_weekdays(self):
        today = datetime.date.today()
        today_weekday = datetime.date.today().weekday()

        days_since_saturday = (today_weekday - 5) % 7
        saturday_of_this_week = today - datetime.timedelta(days=days_since_saturday)

        week_dates_by_index = {}
        for i in range(7):
            date_of_day = saturday_of_this_week + datetime.timedelta(days=i)
            week_dates_by_index[date_of_day.weekday()] = str(date_of_day)
        completed_days = self.get_completed_weekdays()
        active_streak_days = []
        custom_order = [5, 6, 0, 1, 2, 3, 4]
        try:
            today_idx_custom_order = custom_order.index(today_weekday)
        except ValueError:
            return []
        for i in range(today_idx_custom_order, -1, -1):
            day_index = custom_order[i]
            if day_index in completed_days:
                active_streak_days.append(day_index)
            else:
                break
        return active_streak_days
    def edit_task(self, task_id, new_name, new_pio, new_date):
        for task in self.tasks:
            if task.task_id == task_id:
                task.task_name = new_name
                task.task_pio = new_pio
                task.task_date = new_date
                self.save_task_to_json()
                return

    def get_user_tier(self):
        tiers = [
            {"name": 'جوینده', 'icon_dir': 'Icon_T1', 'color': "#22C55E", "min_xp": 0, "min_streak": 0},
            {"name": 'جوانه', 'icon_dir': 'Icon_T2', 'color': "#A3E635", "min_xp": 500, "min_streak": 3},
            {"name": 'استوار', 'icon_dir': 'Icon_T3', 'color': "#3B82F6", "min_xp": 1000, "min_streak": 7},
            {"name": 'پایدار', 'icon_dir': 'Icon_T4', 'color': "#8B5CF6", "min_xp": 2000, "min_streak": 14},
            {"name": 'افسانه', 'icon_dir': 'Icon_T5', 'color': "#F59E0B", "min_xp": 3500, "min_streak": 21},
            {"name": 'اسطوره', 'icon_dir': 'Icon_T6', 'color': "#EC4899", "min_xp": 5000, "min_streak": 30}
        ]
        current_tier = tiers[0]
        next_tier = None
        stars_earned = 0
        for i, tier in enumerate(tiers):
            if self.xp >= tier["min_xp"] and self.streak_count >= tier['min_streak']:
                current_tier = tier
                next_tier = tiers[i + 1] if i + 1 < len(tiers) else None
        if next_tier:
            xp_progress = (self.xp - current_tier["min_xp"]) / (next_tier["min_xp"] - current_tier["min_xp"])
            streak_progress = (self.streak_count - current_tier["min_streak"]) / (
                        next_tier["min_streak"] - current_tier["min_streak"])
            overall_progress = min(1.0, max(0.0, xp_progress))
            stars_earned = round(overall_progress * 5)
            missing_xp = max(0, next_tier["min_xp"] - self.xp)
            missing_streak = max(0, next_tier["min_streak"] - self.streak_count)
            next_name = next_tier["name"]
        else:
            overall_progress = 1.0
            missing_xp = 0
            missing_streak = 0
            stars_earned = 5
            next_name = "حداکثر رتبه"
        return {
            "name": current_tier["name"],
            "icon_dir": current_tier["icon_dir"],
            "color": current_tier["color"],
            "progress": overall_progress,
            "stars_earned": stars_earned,
            "next_tier_name": next_name,
            "missing_xp": missing_xp,
            "missing_streak": missing_streak,
        }
def is_overdue(tsk):
    today_str = datetime.date.today()
    task_date = datetime.datetime.strptime(tsk.task_date, "%Y-%m-%d").date()
    if tsk.is_done == False and task_date < today_str:
        return True
def calc_next_date(date_str, repeat):
    d = datetime.datetime.strptime(date_str, "%Y-%m-%d").date()
    today = datetime.date.today()
    step = datetime.timedelta(days=1 if repeat == "daily" else 7)
    d += step
    while d <= today:
        d+= step
    return str(d)
def create_streak_dashboard(tsk, page=None):
    today_str = str(datetime.date.today())
    streak_status = tsk.last_done_date == today_str
    status_text = 'امروز یه قدم دیگه ادامه دادی✨' if streak_status else "فقط یه قدم کوچیک تا ادامه استریکت🔥"
    text_section = ft.Column(
        expand=True,
        controls = [
            ft.Row(
                controls = [
                    ft.Text("استریک شما", weight=ft.FontWeight.BOLD, size=15, color=ft.Colors.ON_SURFACE),
                    ft.Icon(ft.Icons.WHATSHOT_ROUNDED, color="#FF9100", size=18)
                ],
                alignment=ft.MainAxisAlignment.START,
                spacing=4
            ),
            ft.Text(
                status_text,
                color=ft.Colors.ON_SURFACE_VARIANT,
                size= 12,
                rtl = True,
                text_align=ft.TextAlign.RIGHT,
            ),
            ft.Container(
                content=create_weekdays_row(tsk),
                margin=ft.Margin.only(top=10)
            )
        ],
        alignment = ft.MainAxisAlignment.CENTER,
        horizontal_alignment=ft.CrossAxisAlignment.START,
        spacing = 4
        )
    streak_active = tsk.streak_count > 0
    flame_icon = ft.Icon(ft.Icons.WHATSHOT, color='#FF9100', size=22, scale=ft.Scale(1.0),
                         animate_scale=ft.Animation(600, ft.AnimationCurve.EASE_IN_OUT))
    if page is not None:
        page._streak_active = streak_active
        page._flame_icon_ref = flame_icon
        if not getattr(page, '_flame_pulse_started', False):
            page._flame_pulse_started = True

            async def pulse_flame():
                while True:
                    if getattr(page, '_streak_active', False):
                        await asyncio.sleep(0.6)
                        icon = page._flame_icon_ref
                        icon.scale = ft.Scale(1.25)
                        page.update()
                        await asyncio.sleep(0.6)
                        icon = page._flame_icon_ref
                        if getattr(page, '_streak_active', False):
                            icon.scale = ft.Scale(1)
                            page.update()
                    else:
                        icon = page._flame_icon_ref
                        if icon.scale != ft.Scale(1):
                            icon.scale = ft.Scale(1)
                            page.update()
                        await asyncio.sleep(0.3)
            page.run_task(pulse_flame)
        elif page is not None:
            page._flame_icon_ref = flame_icon
    progress_circle = ft.Container(
        content=ft.Stack(
            controls=[
                ft.ProgressRing(
                    value=1,
                    stroke_width=4,
                    color=ft.Colors.with_opacity(0.25, "#FF5722"),
                    width=90,
                    height=90,
                ),
                ft.ProgressRing(
                    value=min(tsk.streak_count / 30, 1.0) if tsk.streak_count > 0 else 0.0,
                    stroke_width=4.0,
                    color='#FF9100',
                    width=90,

                    height=90,
                ),
                ft.Container(
                    content=ft.Column(
                        controls=[
                            flame_icon,
                            ft.Text(str(tsk.streak_count), color=ft.Colors.ON_SURFACE_VARIANT, size=18, weight=ft.FontWeight.BOLD),
                            ft.Text('روز های متوالی', color='gray', size=9),
                        ],
                        alignment=ft.MainAxisAlignment.CENTER,
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=1,
                    ),
                    width=90,
                    height=90,
                )
            ]
        ),
        alignment=ft.Alignment.CENTER,
    )
    dashboard_card = ft.Container(
        content=ft.Row(
            controls=[
                text_section,
                progress_circle
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER
        ),
        gradient=ft.LinearGradient(
            begin=ft.Alignment.TOP_RIGHT,
            end=ft.Alignment.BOTTOM_LEFT,
            colors=[
                ft.Colors.with_opacity(0.08, "#7C4DFF"),
                ft.Colors.SURFACE_CONTAINER_HIGH,
            ]
        ),
        bgcolor=ft.Colors.SURFACE_CONTAINER_HIGH,
        padding=ft.Padding.all(16),
        border_radius=18,
        margin=ft.Margin.only(bottom=10)
    )
    return dashboard_card
def create_weekdays_row(tsk):
    completed_days = tsk.get_completed_weekdays()
    active_streak_days = tsk.get_active_streak_weekdays()
    week_days=[
        {"label": "شنبه", "index": 5},
        {"label": "یکشنبه", "index": 6},
        {"label": "دوشنبه", "index": 0},
        {"label": "سه شنبه", "index": 1},
        {"label": "چهارشنبه", "index": 2},
        {"label": "پنجشنبه", "index": 3},
        {"label": "جمعه", "index": 4},
    ]
    today_weekday = datetime.date.today().weekday()
    day_widgets = []
    for day in week_days:
        is_today = day["index"] == today_weekday
        is_completed = day["index"] in completed_days
        is_frozen = is_completed and (day['index'] not in active_streak_days)

        if is_frozen:
            circle_color = ft.Colors.with_opacity(0.15, ft.Colors.ON_SURFACE)
            icon_color = ft.Colors.with_opacity(0.4, ft.Colors.ON_SURFACE)
            border_color = ft.Colors.with_opacity(0.25, ft.Colors.ON_SURFACE)
        else:
            circle_color = "#7C4DFF"
            icon_color = ft.Colors.WHITE
            border_color = "#FF9100" if is_today else (
                "#7C4DFF" if is_completed else ft.Colors.with_opacity(0.3, "#7C4DFF"))

        circle_content= None
        if is_completed:
            circle_content = ft.Icon(
                ft.Icons.CHECK,
                color = icon_color,
                size =12
            )
        day_circle = ft.Container(
            content = circle_content,
            alignment = ft.Alignment.CENTER,
            height = 24,
            width = 24,
            shape = ft.BoxShape.CIRCLE,
            bgcolor = circle_color if is_completed else ft.Colors.TRANSPARENT,
            border=ft.Border.all(
                width=1.5,
                color= border_color  if is_today else ("#7C4DFF" if is_completed else ft.Colors.with_opacity(0.3, "#7C4DFF"))
            )
        )
        day_column = ft.Column(
            controls = [
                day_circle,
                ft.Text(
                    day['label'],
                    weight=ft.FontWeight.BOLD if is_today else ft.FontWeight.NORMAL,
                    color=ft.Colors.ON_SURFACE if is_today else ft.Colors.with_opacity(0.6, ft.Colors.ON_SURFACE),
                    size= 9,
                    text_align = ft.TextAlign.CENTER
                ),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=4
        )
        day_widgets.append(day_column)
    return ft.Row(
        controls =
            day_widgets,
        alignment = ft.MainAxisAlignment.SPACE_BETWEEN,
        rtl=True,
        spacing = 5
            )
# GUI
def main(page: ft.Page):
    tsk = App()
    page.title = "مدیریت کار های روزانه هوشمنده"
    page.assets_dir = 'assets'
    page.fonts = {
        'Vazir': "Vazir-Medium.ttf"
    }
    page.theme = ft.Theme(font_family='Vazir')
    haptic = ft.HapticFeedback()
    selected_date = {'value': 'تاریخ'}
    selected_time = {'value': 'ساعت'}
    selected_date_button = None
    selected_time_button = None
    current_sort = {"value": 'تاریخ'}
    page.rtl = True
    page.bgcolor = ft.Colors.SURFACE
    page.theme_mode = ft.ThemeMode.DARK
    date_picker = ft.DatePicker(
        first_date=datetime.date.today()
    )
    time_picker = ft.TimePicker(
        confirm_text = 'تایید' ,
        cancel_text =  'لفو' ,
        hour_label_text = 'ساعت',
        minute_label_text = 'دقیقه',
        error_invalid_text = 'ساعت اشتباه' ,
        hour_format= ft.TimePickerHourFormat.H24,
    )
    page.overlay.append(time_picker)
    page.overlay.append(date_picker)
    def trigger_search():
        update_task_view()
    user_info = tsk.get_user_tier()
    header_tier_icon = ft.Image(src = f"{user_info['icon_dir']}.png", width = 32, height = 32)
    header_tier_title = ft.Text(user_info['name'], size=13)
    header_stars_row = ft.Row(
        controls=[ft.Icon(
            ft.Icons.STAR if i < user_info['stars_earned'] else ft.Icons.STAR_BORDER,
            color='yellow' if i < user_info['stars_earned'] else 'grey',
            size=13
        ) for i in range(5)]
    )
    def go_to_reports(e):
        content_area.content = reports_view(page, app_core= tsk)
        header.visible = False
        page.floating_action_button.visible = False
        page.navigation_bar.selected_index = 2
        page.update()
    header_xp_text = ft.Text(f"{tsk.xp}", size=12)
    header = ft.Container(
        on_click =go_to_reports,
        content=
        ft.Row(
            controls=[
                ft.Row(
                    controls = [
                      ft.Column(
                           controls = [
                            ft.Row(
                                margin=ft.Margin.only(right=51),
                                controls = [
                                    ft.Container(
                                        content=ft.Icon(ft.Icons.ACCOUNT_CIRCLE, size=19.5),
                                        shape=ft.BoxShape.CIRCLE,
                                        border = ft.Border.all(1, user_info['color'])
                                    ),
                                    ft.Text('خوش اومدی کاربر مهمان', size=14)
                                ],
                            ),
                             ft.Container( content =ft.Row(
                                 controls= [
                                     header_tier_icon,
                                     header_tier_title,
                                     header_stars_row,
                                     ft.VerticalDivider(width=1, color=ft.Colors.WHITE),
                                     header_xp_text,
                                     ft.Image(src='xp_icon.png')
                             ],
                                 expand = True
                             ),
                                border_radius = 12,
                                 bgcolor = '#292442',
                                 height = 42,
                                 padding = 8,)
                           ],
                            expand = True
                      )
                    ],
                    alignment=ft.MainAxisAlignment.CENTER
                ),
            ],
            alignment=ft.MainAxisAlignment.CENTER
        ),
        padding=ft.Padding(10, 20, 15, 10)
    )
    def list_title(title, count):
        return ft.Container(
            content = ft.Text(f"{title}({count}):", size=14, weight=ft.FontWeight.BOLD, color=ft.Colors.with_opacity(0.7, ft.Colors.ON_SURFACE_VARIANT)),
            alignment=ft.Alignment.CENTER,
            padding = ft.Padding(top=5 ,bottom=5)
        )
    def update_task_view():
        new_user_info = tsk.get_user_tier()
        header_tier_icon.src = f"{new_user_info['icon_dir']}.png"
        header_tier_title.value = new_user_info['name']
        header_stars_row.controls = [
            ft.Icon(
                ft.Icons.STAR if i < new_user_info['stars_earned'] else ft.Icons.STAR_BORDER,
                color='yellow' if i < new_user_info['stars_earned'] else 'grey',
                size=13
            ) for i in range(5)
        ]
        header_xp_text.value = str(tsk.xp)
        new_cards = []
        task_container.controls.clear()
        search_query = search_input.value.strip().lower() if 'search_input' in locals() or globals() else ""
        if current_sort['value'] == "الفبا":
            tsk.tasks.sort(key=lambda x: (x.is_done, x.task_name))
        elif current_sort['value'] == 'تاریخ':
            tsk.tasks.sort(key=lambda x:(x.is_done, datetime.datetime.strptime(x.task_date, "%Y-%m-%d").date()))
        elif current_sort['value'] == "اولویت":
            pio_order = {'بالا': 1, 'متوسط': 2, 'پایین': 3}
            tsk.tasks.sort(key=lambda x: (x.is_done, pio_order.get(x.task_pio, 4)))
        today_str = datetime.date.today().strftime("%Y-%m-%d")
        pending_cards, done_cards = [], []
        for task in tsk.tasks:
            if filters['hide_done'] and task.is_done:
                continue
            if filters['alarm'] and task.task_time == 'ساعتی انتخاب نشده':
                continue
            if filters['high'] and task.task_pio != 'بالا':
                continue
            if filters['today_only'] and task.task_date != today_str:
                continue
            if filters['custom_date'] and task.task_date != filters['custom_date']:
                continue
            if search_query and search_query not in task.task_name.lower():
                continue
            pio_color = 'red' if task.task_pio == 'بالا' else 'orange' if task.task_pio == 'متوسط' else 'green'
            pio_bg = "#FFEAEA" if task.task_pio == "بالا" else "#FFF3E0" if task.task_pio == "متوسط" else "#E8F5E9"
            if task.is_done:
                card_bg = ft.Colors.SURFACE_CONTAINER_LOW
                text_style = ft.TextStyle(
                    decoration=ft.TextDecoration.LINE_THROUGH,
                    color='gray'
                )
                card_opacity = 0.04
                card_border= None
                opacity_val = 0.6
            elif is_overdue(task) == True:
                card_bg = ft.Colors.with_opacity(0.15, "RED")
                card_opacity = 0.10
                text_style = ft.TextStyle(color=ft.Colors.ON_SURFACE, weight=ft.FontWeight.BOLD)
                card_border = ft.Border.all(3, 'RED')
            else:
                card_bg = ft.Colors.SURFACE_CONTAINER_HIGH
                text_style = ft.TextStyle(
                    color= ft.Colors.ON_SURFACE,
                    weight=ft.FontWeight.BOLD
                )
                opacity_val = 1.0
                card_border = None
                card_opacity = 0.08
            def toggle_checkbox(t, e):
                t.is_done = e.control.value
                t.completed_date = str(datetime.date.today()) if t.is_done else None
                if t.is_done:
                    tsk.spawn_next(t)
                else:
                    tsk.undo_spawn(t)
                today = str(datetime.date.today())
                xp_cap = 150

                if t.task_pio == 'بالا':
                    xp_amount = 30
                elif t.task_pio == 'متوسط':
                    xp_amount = 20
                elif t.task_pio == 'پایین':
                    xp_amount = 10
                else:
                    xp_amount = 0

                if tsk.last_xp_date != today:
                    tsk.daily_xp_earned = 0
                    tsk.last_xp_date = today

                old_streak = tsk.streak_count
                tsk.update_streak_logic(is_done=t.is_done)

                # if t.is_done:
                #     remaining = max(0, xp_cap - tsk.daily_xp_earned)
                #     actual_gain = min(xp_amount, remaining)
                #     tsk.xp += actual_gain
                #     tsk.daily_xp_earned += actual_gain
                #     if tsk.streak_count >= old_streak:
                #         try:
                #             page.run_task(haptic.medium_impact)
                #         except:
                #             pass
                # else:
                #     tsk.xp = max(0, tsk.xp - xp_amount)
                #     tsk.daily_xp_earned = max(0, tsk.daily_xp_earned - xp_amount)
                if t.is_done:
                    remaining = max(0, xp_cap - tsk.daily_xp_earned)
                    actual_gain = min(xp_amount, remaining)
                    tsk.xp += actual_gain
                    tsk.daily_xp_earned += actual_gain
                    if tsk.streak_count >= old_streak:
                        try:
                            page.run_task(haptic.medium_impact)
                        except:
                            pass
                else:
                    tsk.xp = max(0, tsk.xp - xp_amount)
                    tsk.daily_xp_earned = max(0, tsk.daily_xp_earned - xp_amount)
                tsk.save_task_to_json()
                content_area.content = ft.Column(
                    controls=[create_streak_dashboard(tsk, page), search_sec, filter_row, task_container],
                    expand=True,
                    spacing=10
                )
                page.update()
                update_task_view()
            def open_overdue_dialog(t, e):
                overdue_bottom_sheet(page, task = t, app_core=tsk, update_task_view=update_task_view)
            def open_delete_dialog(t_id):
                def confirm_delete(e):
                    tsk.delete_task(t_id)
                    update_task_view()
                    delete_dialog.open = False
                    page.update()

                def cancel_delete(e):
                    delete_dialog.open = False
                    page.update()

                delete_dialog = ft.AlertDialog(
                    rtl=True,
                    modal=True,
                    title=ft.Text("حذف کردن کار"),
                    content=ft.Text('آیا از حذف این کار مطمئن هستید؟'),
                    actions=[
                        ft.TextButton('تایید', on_click=confirm_delete, style=ft.ButtonStyle(color='red')),
                        ft.TextButton("لغو", on_click=cancel_delete)
                    ],
                    actions_alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                )
                page.overlay.append(delete_dialog)
                delete_dialog.open = True
                page.update()
            new_card = ft.Container(
                on_click=(lambda e, t=task: open_overdue_dialog(t, e) if is_overdue(t) else None),
                ink = is_overdue(task),
                offset = ft.Offset(0, 1),
                opacity = 0.0,
                animate_offset = ft.Animation(450, ft.AnimationCurve.EASE_OUT_CUBIC),
                animate_opacity = ft.Animation(450, ft.AnimationCurve.EASE_IN),
                content=ft.Column(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Checkbox(
                                    value=task.is_done,
                                    on_change=lambda e, t=task: toggle_checkbox(t, e)
                                ),
                                ft.Container(
                                    content=ft.Text(
                                        task.task_name,
                                        size=16,
                                        style=text_style,
                                        overflow=ft.TextOverflow.ELLIPSIS,
                                        max_lines=2
                                    ),
                                    expand=True,
                                ),
                                ft.PopupMenuButton(
                                    icon=ft.Icons.MORE_VERT,
                                    icon_color='gray',
                                    items=[
                                        ft.PopupMenuItem(
                                            'ویرایش کار',
                                            icon=ft.Icons.EDIT,
                                            on_click=lambda e, t=task: add_task_sheet(e, task_to_edit=t)
                                        ),
                                        ft.PopupMenuItem(
                                            'حذف کار',
                                            icon=ft.Icons.DELETE_OUTLINED,
                                            on_click=lambda e: open_delete_dialog(task.task_id)
                                        )
                                    ]
                                )
                            ],
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        ),
                        ft.Row(
                            controls=[
                                ft.Row(
                                    controls=[
                                        ft.Icon(ft.Icons.CALENDAR_MONTH, size=14, color='gray'),
                                        ft.Text(task.task_date, size=12, color='gray'),
                                        ft.Text(" | ", color='gray', size=12),
                                        ft.Icon(ft.Icons.ACCESS_TIME, size=14, color='gray'),
                                        ft.Text(task.task_time, size=12, color='gray'),
                                    ],
                                    spacing=4,
                                    tight=True
                                ),
                                ft.Container(
                                    content=ft.Row(
                                        controls=[
                                            ft.Icon(ft.Icons.CIRCLE, color=pio_color, size=10),
                                            ft.Text(
                                                task.task_pio,
                                                size=12,
                                                weight=ft.FontWeight.BOLD,
                                                color=pio_color,
                                            )
                                        ],
                                        tight=True,
                                        spacing=4
                                    ),
                                    bgcolor=pio_bg,
                                    padding=ft.Padding(10, 4, 10, 4),
                                    border_radius= 15,
                                )
                            ],
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER
                        )
                    ],
                    spacing=10,
                ),
                gradient=ft.LinearGradient(
                    begin=ft.Alignment.TOP_RIGHT,
                    end=ft.Alignment.BOTTOM_LEFT,
                    colors=[
                        ft.Colors.with_opacity(card_opacity, "#7C4DFF"),
                        card_bg
                    ]
                ),
                padding=15,
                border_radius=12,
            )
            (done_cards if task.is_done else pending_cards).append(new_card)
        if pending_cards:
            task_container.controls.append(list_title("انجام نشده", len(pending_cards)))
            task_container.controls.extend(pending_cards)
        if done_cards:
            task_container.controls.append(list_title("انجام شده", len(done_cards)))
            task_container.controls.extend(done_cards)
        new_cards = pending_cards + done_cards
        page.run_task(reveal_task_cards, new_cards)
        page.update()
    async def reveal_task_cards(cards):
        await asyncio.sleep(0.05)
        for i, c in enumerate(cards):
            await asyncio.sleep(0.010)
            c.offset = ft.Offset(0, 0)
            c.opacity = 1
            page.update()
    def add_task_sheet(e, task_to_edit=None):
        today_str = str(datetime.date.today())
        selected_date['value'] = task_to_edit.task_date if task_to_edit else today_str
        nonlocal selected_date_button, selected_time_button
        initial_name = task_to_edit.task_name if task_to_edit else ''
        initial_pio = task_to_edit.task_pio if task_to_edit else None
        selected_time['value'] = task_to_edit.task_time if task_to_edit else 'ساعتی انتخاب نشده'
        initial_time_text = (
            task_to_edit.task_name if task_to_edit
            else ("ساعتی انتخاب نشده" if selected_date['value'] != 'تاریخ' else "اول تاریخ را انتخاب کنید")        )


        def save_click(e):
            name = task_name_input.value
            priority = pio_dropdown.value if pio_dropdown.value else 'متوسط'
            owner = "User"
            repeat = None if repeat_dropdown.value in (None, 'none') else repeat_dropdown.value
            if name:
                if task_to_edit:
                    old_repeat = task_to_edit.repeat
                    task_to_edit.task_name = name
                    task_to_edit.task_pio = priority
                    task_to_edit.task_date = selected_date['value']
                    task_to_edit.task_time = selected_time['value']
                    task_to_edit.repeat = repeat
                    if task_to_edit.is_done and repeat != old_repeat:
                        tsk.undo_spawn(task_to_edit)
                    if repeat:
                        tsk.spawn_next(task_to_edit)
                    tsk.save_task_to_json()
                else:
                    tsk.add_task(name=name, pio=priority, owner=owner, date=selected_date['value'], time=selected_time['value'], repeat=repeat)
                update_task_view()
                bottom_sheet.open = False
                page.update()

        bottom_sheet = ft.BottomSheet(
            ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Row(
                            controls=[
                                task_name_input := ft.TextField(
                                    value=initial_name,
                                    hint_text='افزودن کار جدید',
                                    prefix_icon=ft.Icons.ADD,
                                    rtl=True,
                                    border=ft.OutlineInputBorder(border_radius=13,side=ft.BorderSide(color=ft.Colors.TRANSPARENT,width=0)),
                                    bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
                                    expand=True
                                ),
                            ],
                        ),
                                ft.Row(
                                    controls = [
                                        repeat_dropdown := ft.Dropdown(
                                            rtl=True,
                                            border=ft.OutlineInputBorder(border_radius=13),
                                            expand=3,
                                            value = (task_to_edit.repeat or 'none') if task_to_edit else 'none',
                                            options=[
                                                ft.dropdown.Option(key = 'none', text="بدون تکرار"),
                                                ft.dropdown.Option(key = 'daily', text="روزانه"),
                                                ft.dropdown.Option(key = 'weekly', text = "هفتگی")
                                            ]
                                        ),
                                        pio_dropdown := ft.Dropdown(
                                            rtl=True,
                                            label=ft.Text('اولویت', size=14, text_align=ft.TextAlign.CENTER),
                                            value=initial_pio,
                                            options=[
                                                ft.dropdown.Option("بالا"),
                                                ft.dropdown.Option("متوسط"),
                                                ft.dropdown.Option("پایین"),
                                            ],
                                            border=ft.OutlineInputBorder(border_radius=13),
                                            height=50,
                                            expand= 7,
                                        ),
                                    ],
                                ),
                                ft.Row(
                                    controls = [
                                        selected_date_button := ft.OutlinedButton(
                                            ft.Text(selected_date['value'], size=11, no_wrap=True,
                                                    overflow=ft.TextOverflow.ELLIPSIS, max_lines=1),
                                            icon=ft.Icons.CALENDAR_MONTH,
                                            icon_color="#7C4DFF",
                                            style=ft.ButtonStyle(
                                                shape=ft.RoundedRectangleBorder(radius=10)
                                            ),
                                            height=50,
                                            expand=True,
                                            on_click=open_date_picker
                                        ),
                                        selected_time_button := ft.OutlinedButton(
                                            ft.Text(initial_time_text, size=11, no_wrap=True,
                                                    overflow=ft.TextOverflow.ELLIPSIS, max_lines=1),
                                            icon=ft.Icons.ACCESS_TIME,
                                            icon_color="#7C4DFF",
                                            on_click=open_time_picker,
                                            style=ft.ButtonStyle(bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
                                                                 shape=ft.RoundedRectangleBorder(radius=10)),
                                            height=50,
                                            expand=True,
                                            disabled = True if selected_date['value'] == "تاریخ" else False,
                                        )
                                    ],
                                    spacing=10,
                                ),
                        ft.Row(
                            controls=[
                               ft.OutlinedButton(
                                    'ذخیره کار',
                                    icon=ft.Icons.SAVE,
                                    icon_color="#7C4DFF",
                                    style=ft.ButtonStyle(
                                        shape=ft.RoundedRectangleBorder(radius=10)
                                    ),
                                    height=52,
                                    expand=True,
                                    on_click=save_click,
                                    disabled = True if selected_date['value'] == 'تاریخ' else False
                                )
                            ]
                        )
                    ],
                    tight=True
                ),
                padding=ft.Padding(20, 25, 20, 35),
                border_radius=ft.BorderRadius.only(top_left=24, top_right=24),
                gradient=ft.LinearGradient(
                    begin=ft.Alignment.TOP_CENTER,
                    end=ft.Alignment.BOTTOM_CENTER,
                    colors=[
                        "#1A1235",
                        "#121214",
                    ]
                ),
            ),
        )
        page.show_dialog(bottom_sheet)
        page.update()

        def date_changed(e):
            if date_picker.value:
                corrected_date = date_picker.value + timedelta(days=1)
                selected_date['value'] = str(corrected_date).split()[0]
                if selected_date_button:
                    selected_date_button.text = selected_date['value']
                    selected_date_button.content = ft.Text(selected_date['value'])
                    selected_date_button.update()
                if selected_date_button:
                    if selected_time_button:
                        selected_time_button.disabled = False
                        selected_time_button.content = ft.Text("ساعتی انتخاب نشده", size=11)
                        selected_time_button.update()

        def time_changed(e):
            if time_picker.value:
                selected_hour = time_picker.value.hour
                selected_minute = time_picker.value.minute

                now = datetime.datetime.now()
                today_str = str(datetime.date.today())

                if selected_date['value'] == today_str:
                    if (selected_hour < now.hour) or (selected_hour == now.hour and selected_minute < now.minute):
                        def close_alert(e):
                            alert_dialog.open = False
                            page.update()

                        alert_dialog = ft.AlertDialog(
                            rtl=True,
                            title=ft.Text("خطای انتخاب زمان ⚠️", weight=ft.FontWeight.BOLD),
                            content=ft.Text(" ساعت انتخاب‌شده نمی‌تواند مربوط به گذشته باشد."),
                            actions=[
                                ft.TextButton("متوجه شدم", on_click=close_alert, rtl=True)
                            ],
                            actions_alignment=ft.MainAxisAlignment.END
                        )

                        page.overlay.append(alert_dialog)
                        alert_dialog.open = True
                        selected_time['value'] = 'ساعتی انتخاب نشده'
                        if selected_time_button:
                            selected_time_button.text = selected_time['value']
                            selected_time_button.content = ft.Text(selected_time['value'])
                            selected_time_button.update()
                        page.update()
                        return

                selected_time['value'] = f"{selected_hour:02d}:{selected_minute:02d}"
                if selected_time_button:
                    selected_time_button.text = selected_time['value']
                    selected_time_button.content = ft.Text(selected_time['value'])
                    selected_time_button.update()
                page.update()

        date_picker.on_change = date_changed
        time_picker.on_change = time_changed

    def open_date_picker(e):
            date_picker.open = True
            page.update()

    def open_time_picker(e):
            time_picker.open = True
            page.update()

    task_container = ft.ListView(
        spacing=10,
        expand=True,
    )
    def change_sort(sort_type):
        current_sort['value'] = sort_type
        update_task_view()
    search_input = ft.TextField(
        hint_text="برای جستجو کلمه را وارد کنید..",
        prefix_icon= ft.Icon(ft.Icons.SEARCH, size=19),
        border=ft.OutlineInputBorder(border_radius=13, side=ft.BorderSide(color=ft.Colors.TRANSPARENT, width=0)),
        bgcolor= ft.Colors.SURFACE_CONTAINER_HIGHEST,
        height=45,
        text_size=11,
        expand=True,
        on_change=lambda e: trigger_search()
    )
    filters = {
        'hide_done': False,
        'today_only': False,
        'high': False,
        'alarm': False,
        'custom_date': None
    }
    filters = {
        'hide_done': False,
        'today_only': False,
        'high': False,
        'alarm': False,
        'custom_date': None
    }
    date_chip_text = ft.Text(
        filters['custom_date'] if filters['custom_date'] else "انتخاب تاریخ خاص",
        size=11,
        color=ft.Colors.ON_SURFACE_VARIANT
    )

    filter_date_picker = ft.DatePicker()
    page.overlay.append(filter_date_picker)

    def open_filter_date_picker(e):
        def on_filter_date_selected(e_date):
            if filter_date_picker.value:
                corrected_date = filter_date_picker.value + timedelta(days=1)
                selected_str = str(corrected_date).split()[0]
                filters['custom_date'] = selected_str
                date_chip_text.value = selected_str
                date_filter_chip.selected = True
                update_task_view()
                page.update()

        filter_date_picker.on_change = on_filter_date_selected
        filter_date_picker.open = True
        page.update()

    def clear_or_open_date_picker(e):
        if filters['custom_date'] is not None:
            filters['custom_date'] = None
            date_chip_text.value = "انتخاب تاریخ خاص"
            date_filter_chip.selected = False
            update_task_view()
            page.update()
        else:
            open_filter_date_picker(e)

    date_filter_chip = ft.Chip(
        label=date_chip_text,
        leading=ft.Icon(ft.Icons.CALENDAR_MONTH_OUTLINED, size=16, color="#7C4DFF"),
        selected=filters['custom_date'] is not None,
        on_select=clear_or_open_date_picker,
        bgcolor=ft.Colors.SURFACE_CONTAINER_HIGH,
        shape=ft.RoundedRectangleBorder(radius=15)
    )

    def filter_chips():
        def on_chip_click(e, key):
            filters[key] = e.control.selected
            update_task_view()
        return ft.Row(
            controls = [
                ft.Chip(
                    ft.Text("پنهان کردن تکمیل شده‌ها", size=11, color=ft.Colors.ON_SURFACE_VARIANT),
                    leading=ft.Icon(ft.Icons.VISIBILITY_OFF_OUTLINED, size=16, color="#7C4DFF"),
                    selected = filters['hide_done'],
                    on_select = lambda e: on_chip_click(e, 'hide_done'),
                    bgcolor = ft.Colors.SURFACE_CONTAINER_HIGH,
                    shape=ft.RoundedRectangleBorder(radius=15)
                ),
                ft.Chip(
                    ft.Text("کارهای امروز", size=11, color=ft.Colors.ON_SURFACE_VARIANT),
                    leading=ft.Icon(ft.Icons.TODAY_OUTLINED, size=16, color="#7C4DFF"),
                    selected = filters['today_only'],
                    on_select = lambda e: on_chip_click(e, 'today_only'),
                    bgcolor = ft.Colors.SURFACE_CONTAINER_HIGH,
                    shape = ft.RoundedRectangleBorder(radius=15)
                ),
                ft.Chip(
                    ft.Text("اولویت بالا", size=11, color=ft.Colors.ON_SURFACE_VARIANT),
                    leading=ft.Icon(ft.Icons.CIRCLE_ROUNDED, size=16, color="red"),
                    selected=filters['high'],
                    on_select=lambda e: on_chip_click(e, 'high'),
                    bgcolor=ft.Colors.SURFACE_CONTAINER_HIGH,
                    shape=ft.RoundedRectangleBorder(radius=15)
                ),
                ft.Chip(
                    ft.Text("آلارم دار", size=11, color=ft.Colors.ON_SURFACE_VARIANT),
                    leading=ft.Icon(ft.Icons.ALARM_OUTLINED, size=16, color="#7C4DFF"),
                    selected=filters['alarm'],
                    on_select=lambda e: on_chip_click(e, 'alarm'),
                    bgcolor=ft.Colors.SURFACE_CONTAINER_HIGH,
                    shape=ft.RoundedRectangleBorder(radius=15)
                ),
                ft.Chip(
                    date_chip_text,
                    leading=ft.Icon(ft.Icons.CALENDAR_MONTH_OUTLINED, size=16, color="#7C4DFF"),
                    selected=filters['custom_date'] is not None,
                    on_select=clear_or_open_date_picker,
                    bgcolor=ft.Colors.SURFACE_CONTAINER_HIGH,
                    shape=ft.RoundedRectangleBorder(radius=15)
                )
            ],
            scroll=ft.ScrollMode.AUTO
        )
    filter_row = filter_chips()
    search_sec = ft.Container(
        content=ft.Row(
            controls=[
                search_input,
                ft.PopupMenuButton(
                    content=ft.Container(
                        content=ft.Row(
                            controls=[
                                ft.Icon(ft.Icons.TUNE, size=18, color=ft.Colors.ON_SURFACE),
                                ft.Text('مرتب سازی', size=14, color=ft.Colors.ON_SURFACE, weight=ft.FontWeight.BOLD),
                                ft.Icon(ft.Icons.KEYBOARD_ARROW_DOWN, size=16, color=ft.Colors.ON_SURFACE),
                            ],
                            alignment=ft.MainAxisAlignment.CENTER,
                            spacing=3
                        ),
                        bgcolor=ft.Colors.SURFACE_CONTAINER_HIGH,
                        padding=12,
                        height=45,
                        border_radius = 15,
                        border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT),
                    ),
                    items=[
                        ft.PopupMenuItem(
                            'بر اساس الفبا',
                            icon=ft.Icons.SORT_BY_ALPHA,
                            on_click=lambda e: change_sort( "الفبا")
                        ),
                        ft.PopupMenuItem(
                            "بر اساس تاریخ",
                            icon=ft.Icons.CALENDAR_TODAY,
                            on_click=lambda e: change_sort("تاریخ")
                        ),
                        ft.PopupMenuItem(
                            "بر اساس اولویت",
                            ft.Icons.LOW_PRIORITY,
                            on_click=lambda e: change_sort("اولویت")
                        ),
                    ]
                )
            ],
            spacing=10
        )
    )

    page.floating_action_button = ft.FloatingActionButton(
        ft.Icon(ft.Icons.ADD, color="white"),
        bgcolor="#7C4DFF",
        on_click=add_task_sheet,
    )
    content_area = ft.Container(
        content=ft.Column(
            controls = [
                create_streak_dashboard(tsk, page), search_sec, filter_row, task_container
            ],
            spacing = 10,
            expand = True
        ),
        expand = True,
    )
    update_task_view()
    def on_nav_change(e):
        index = e.control.selected_index
        if index == 1:
            content_area.content = ft.Column(
                controls=[create_streak_dashboard(tsk, page), search_sec, filter_row, task_container],
                expand=True,
                spacing=10
            )
            page.floating_action_button.visible = True
            header.visible = True
            update_task_view()
        elif index == 0:
            content_area.content = settings_view(page, app_core=tsk)
            page.floating_action_button.visible = False
            header.visible = False
        elif index == 2:
            content_area.content = reports_view(page, app_core=tsk)
            page.floating_action_button.visible = False
            header.visible = False
        page.update()
    page.navigation_bar = ft.NavigationBar(
        selected_index=1,
        indicator_color="#7C4DFF",
        on_change = on_nav_change,
        destinations=[
            ft.NavigationBarDestination(
                icon=ft.Icons.SETTINGS_OUTLINED,
                selected_icon=ft.Icons.SETTINGS,
                label="تنظیمات"
            ),
            ft.NavigationBarDestination(
                icon=ft.Icons.HOME_OUTLINED,
                selected_icon=ft.Icons.HOME,
                label="خانه"
            ),
            ft.NavigationBarDestination(
                icon=ft.Icons.BAR_CHART_OUTLINED,
                selected_icon=ft.Icons.BAR_CHART,
                label="گزارشات"
            )
        ],
    )
    def show_streak_alert(page, tsk):
        def close_alert(e):
            alert.open = False
            page.update()
        if tsk.streak_burned:
            def close_alert(e):
                alert.open = False
                page.update()
            alert = ft.AlertDialog(
                title = ft.Text('استریکت رو از دست دادی!😢', rtl=True),
                content = ft.Text("استریکت از دست رفت! آماده ای از اول درستش کنیم؟⚡", rtl=True),
                actions = [
                    ft.TextButton('دوباره از اول شروع میکنم🔥', on_click=close_alert)
                ],
                actions_alignment = ft.MainAxisAlignment.END
            )
            tsk.streak_burned = False
            page.overlay.append(alert)
            alert.open = True
            page.update()
    tsk.check_and_reset_streak()
    update_task_view()
    show_streak_alert(page, tsk)
    page.add(header, content_area)
    page.update()

if __name__ == "__main__":
    ft.run(main)