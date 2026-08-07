import flet as ft
import datetime
def reports_view(page: ft.Page, app_core):
    header = ft.Container(
        content=ft.Row(
            controls=[
                ft.Icon(ft.Icons.BAR_CHART, color="#7C4DFF", size=20),
                ft.Text('گزارشات', color=ft.Colors.ON_SURFACE_VARIANT, size= 16),
                ft.Container(
                    width = 15
                )
            ],
            alignment = ft.MainAxisAlignment.SPACE_BETWEEN
        ),
        padding=ft.Padding(10, 30, 15, 10)
    )
    def create_gamification_card(tsk):
        xp_per_level = 100
        current_level = (tsk.xp // xp_per_level) +1
        xp_in_current_level = tsk.xp % xp_per_level
        xp_needed_for_next = xp_per_level - xp_in_current_level
        completed_today = tsk.get_today_completed_count()
        remaining_today = tsk.get_today_remaining_count()
        total_today = completed_today + remaining_today
        if total_today > 0:
            progress_ratio = completed_today / total_today
        else:
            progress_ratio = 0.0
        progress_percentage = int(progress_ratio * 100)
        def real_stats():
            today = datetime.date.today()
            current_month = today.month
            current_year = today.year
            completed_this_month = []
            for task in tsk.tasks:
                if task.is_done == True:
                    try:
                        task_date = datetime.datetime.strptime(task.task_date, "%Y-%m-%d").date()
                        if task_date.month == current_month and task_date.year == current_year:
                            completed_this_month.append(task)
                    except (ValueError, AttributeError):
                        continue
            return completed_this_month
        monthly_tasks = real_stats()
        monthly_count = len(monthly_tasks)

        def stat_item(icon , icon_color, value, label):
            return ft.Column(
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                controls = [
                    ft.Icon(icon, color=icon_color, size=18),
                    ft.Text(value, size=14, weight=ft.FontWeight.BOLD, color=ft.Colors.ON_SURFACE_VARIANT),
                    ft.Text(label, size=10, color=ft.Colors.ON_SURFACE_VARIANT)
                ],
                spacing = 2
            )
        card_1 = ft.Container(
            padding = 18,
            border_radius = 20,
            bgcolor = ft.Colors.SURFACE_CONTAINER_HIGHEST,
            gradient = ft.LinearGradient(
                begin = ft.Alignment.TOP_RIGHT,
                end = ft.Alignment.BOTTOM_LEFT,
                colors=[
                    ft.Colors.with_opacity(0.12, "#7C4DFF"),
                    ft.Colors.SURFACE_CONTAINER_HIGH,
                ]
            ),
            border = ft.Border.all(1, ft.Colors.with_opacity(0.1, ft.Colors.OUTLINE)),
            content =
            ft.Row(
                controls = [
                    ft.Column(
                        controls=[
                            ft.Text('عالیه🔥', color=ft.Colors.ON_SURFACE_VARIANT, size=18, weight=ft.FontWeight.BOLD),
                            ft.Text('فقط و روز دیگه داری', color=ft.Colors.ON_SURFACE_VARIANT, size=13),
                            ft.Divider(height = 10, color=ft.Colors.ON_SURFACE_VARIANT),
                                ft.Row(
                                    controls = [
                                        ft.Container(content=stat_item(ft.Icons.STAR_ROUNDED, ft.Colors.AMBER_400, tsk.xp, 'xp'), expand = True),
                                        ft.VerticalDivider(width=1, color=ft.Colors.with_opacity(0.15,ft.Colors.ON_SURFACE)),
                                        ft.Container(content=stat_item(ft.Icons.MILITARY_TECH_ROUNDED, "#7C4DFF", current_level,"سطح"), expand=True),
                                        ft.VerticalDivider(width=1, color=ft.Colors.with_opacity(0.15,ft.Colors.ON_SURFACE)),
                                        ft.Container(content = stat_item(ft.Icons.TRENDING_UP_ROUNDED, ft.Colors.GREEN_400, xp_needed_for_next, "سطح بعدی"), expand = True),
                                       ],
                                    alignment=ft.MainAxisAlignment.SPACE_AROUND,
                                    spacing = 6,
                                    height = 55
                                    )

                                ],
                                expand=True,
                                alignment=ft.MainAxisAlignment.START
                    ),
                    ft.Container(
                        content=ft.Stack(
                            controls=[
                                ft.ProgressRing(
                                    height = 120,
                                    width = 120,
                                    value=1,
                                    stroke_width=6,
                                    color=ft.Colors.with_opacity(0.25, "#FF5722"),
                                ),
                                ft.ProgressRing(
                                    value=min(tsk.streak_count / 30, 1.0) if tsk.streak_count > 0 else 0.0,
                                    stroke_width=4.0,
                                    color='#FF9100',
                                    width=120,
                                    height=120,
                                ),
                                ft.Container(
                                    content=ft.Column(
                                        controls=[
                                            ft.Icon(ft.Icons.WHATSHOT, color='#FF9100', size=26),
                                            ft.Text(str(tsk.streak_count), color=ft.Colors.ON_SURFACE_VARIANT, size=22,
                                                    weight=ft.FontWeight.BOLD),
                                            ft.Text('روز های متوالی', color='gray', size=10),
                                        ],
                                        alignment=ft.MainAxisAlignment.SPACE_EVENLY,
                                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                                        spacing=0,
                                    ),
                                    width=120,
                                    height=120,
                                )
                            ]
                        ),
                        alignment=ft.Alignment.CENTER,
                    )
                ]
            )
        )
        card_2 = ft.Container(
            padding=18,
            border_radius=20,
            bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
            gradient=ft.LinearGradient(
                begin=ft.Alignment.TOP_RIGHT,
                end=ft.Alignment.BOTTOM_LEFT,
                colors=[
                    ft.Colors.with_opacity(0.12, "#7C4DFF"),
                    ft.Colors.SURFACE_CONTAINER_HIGH,
                ]
            ),
            content = ft.Column(
                controls = [
                    ft.Row(
                        controls = [
                            ft.Icon(ft.Icons.CALENDAR_MONTH, color = "#7C4DFF", size=15),
                            ft.Text('عملکرد امروز' , color=ft.Colors.ON_SURFACE_VARIANT, size=15),
                        ]
                    ),
                    ft.Row(
                        expand= True,
                        alignment=ft.MainAxisAlignment.START,
                        controls = [
                            ft.Column(
                                controls = [
                                    ft.Row(
                                        controls = [
                                            ft.Icon(ft.Icons.FORMAT_LIST_BULLETED_ROUNDED, color="#7C4DFF", size=18),
                                            ft.Column(
                                                controls = [
                                                    ft.Text(str(remaining_today), color=ft.Colors.ON_SURFACE_VARIANT, size=14, weight=ft.FontWeight.BOLD),
                                                    ft.Text('باقی مانده', color=ft.Colors.ON_SURFACE_VARIANT, size=12),
                                                ],
                                                horizontal_alignment = ft.CrossAxisAlignment.CENTER,
                                                spacing = 2
                                            ),
                                            ft.VerticalDivider(width=1, color=ft.Colors.with_opacity(0.15,ft.Colors.ON_SURFACE)),
                                            ft.Column(
                                                controls=[
                                                    ft.Text(str(completed_today), color=ft.Colors.ON_SURFACE_VARIANT, size=14,weight=ft.FontWeight.BOLD),
                                                    ft.Text('انجام شده', color=ft.Colors.ON_SURFACE_VARIANT, size=12),
                                                ],
                                                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                                                spacing=2
                                            )
                                        ],
                                        alignment=ft.MainAxisAlignment.SPACE_EVENLY,
                                        expand = True,
                                        height = 42
                                    ),
                                    ft.ProgressBar(
                                        value= progress_ratio,
                                        border_radius = 12,
                                        bgcolor = 'gray',
                                        color = "#7C4DFF",
                                        margin=ft.Margin.only(top=10)
                                    )
                                ],
                                expand = True
                            ),
                            ft.Row(
                                controls = [
                                    ft.Container(
                                        height = 90,
                                        width = 90,
                                        content =
                                            ft.Stack(
                                                alignment = ft.Alignment.CENTER,
                                                controls = [
                                                    ft.ProgressRing(
                                                        value = 1,
                                                        color=ft.Colors.with_opacity(0.30, "#7C4DFF"),
                                                        stroke_width = 5.5,
                                                        height = 75,
                                                        width=75
                                                    ),
                                                    ft.ProgressRing(
                                                        value = progress_ratio,
                                                        color="#7C4DFF",
                                                        stroke_width=5.5,
                                                        height=75,
                                                        width=75
                                                    ),
                                                    ft.Container(
                                                        content = ft.Column(
                                                            alignment=ft.MainAxisAlignment.CENTER,
                                                            controls = [
                                                                ft.Text(f"{progress_percentage}", color = ft.Colors.ON_SURFACE_VARIANT, size=16),
                                                                ft.Text("پیشرفت" ,size=10, color=ft.Colors.ON_SURFACE_VARIANT)
                                                            ],
                                                            horizontal_alignment = ft.CrossAxisAlignment.CENTER,                                                        )
                                                    )
                                                ]
                                            )
                                    )
                                ]
                            )
                        ]
                            )
                        ]
                    )
        )
        def weekly_report(text, progress, tasks_done):
            bar_height = 70
            bar_width = 22
            min_fill = 6

            fill_height = max(bar_height * min(max(progress, 0), 1), min_fill)

            bar_fill = ft.Container(
                width=bar_width,
                height=fill_height,
                bgcolor="#7C4DFF",
                border_radius=8,
                animate=ft.Animation(400, ft.AnimationCurve.EASE_OUT),
            )

            bar_track = ft.Container(
                width=bar_width,
                height=bar_height,
                alignment=ft.Alignment.BOTTOM_CENTER,
                content=bar_fill,
            )
            return ft.Column(
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                controls = [
                    ft.Text(text, color=ft.Colors.ON_SURFACE_VARIANT, size=14),
                    bar_track,
                    ft.Text(tasks_done, color=ft.Colors.ON_SURFACE_VARIANT, size=12)
                ]
            )

        card_3 = ft.Container(
            padding=18,
            border_radius=20,
            bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
            gradient=ft.LinearGradient(
                begin=ft.Alignment.TOP_RIGHT,
                end=ft.Alignment.BOTTOM_LEFT,
                colors=[
                    ft.Colors.with_opacity(0.12, "#7C4DFF"),
                    ft.Colors.SURFACE_CONTAINER_HIGH,
                ]
            ),
            content = ft.Column(
                controls = [
                    ft.Row(
                        controls = [
                            ft.Icon(ft.Icons.ASSIGNMENT, color = "#7C4DFF", size=15),
                            ft.Text('عملکرد هفته' , color=ft.Colors.ON_SURFACE_VARIANT, size=15),
                        ]
                    ),
                    ft.Row(
                        controls= [
                            weekly_report('ش', 0.43, 4),
                            weekly_report('ی', 0.58, 6),
                            weekly_report('د', 0.20, 2),
                            weekly_report('س', 0.78, 5),
                            weekly_report('چ', 0.55, 4),
                            weekly_report('پ', 0.0, 0),
                            weekly_report('ج', 0.35, 3),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN
                    ),
                    ft.Container(
                        content =
                        ft.Row(
                            controls = [
                                ft.Text('مشاهده جزئیات بیشتر', color=ft.Colors.ON_SURFACE_VARIANT, size=12)
                            ],
                            alignment = ft.MainAxisAlignment.CENTER
                        ),
                        border_radius = 9,
                        expand = True,
                        height = 40,
                        border=ft.Border.all(1.5, ft.Colors.GREY),
                        margin=ft.Margin.only(top=4)
                    )
                    ]
            )
        )
        card_4 = ft.Container(
            padding=18,
            border_radius=20,
            bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
            gradient=ft.LinearGradient(
                begin=ft.Alignment.TOP_RIGHT,
                end=ft.Alignment.BOTTOM_LEFT,
                colors=[
                    ft.Colors.with_opacity(0.12, "#7C4DFF"),
                    ft.Colors.SURFACE_CONTAINER_HIGH,
                ]
            ),
            content = ft.Column(
                controls = [
                    ft.Row(
                        controls = [
                            ft.Icon(ft.Icons.EMOJI_EVENTS, color = "#7C4DFF", size=15),
                            ft.Text('نشان ها' , color=ft.Colors.ON_SURFACE_VARIANT, size=15),
                        ]
                    ),
                    ft.Container(
                        content = ft.Row(
                            controls = [
                                ft.Text('به زودی...', color=ft.Colors.ON_SURFACE_VARIANT, size=14),
                                ft.Icon(ft.Icons.STAR, color=ft.Colors.ON_SURFACE_VARIANT, size=15),
                            ],
                            alignment = ft.MainAxisAlignment.CENTER
                        ),
                        border_radius = 14,
                        expand = True,
                        height = 60,
                        border = ft.Border.all(1.5, ft.Colors.GREY),
                        margin = ft.Margin.only(top=8)
                    )
                ]
            )
        )
        def all_stats(tasks_done, icon, icon_color, text):
            return ft.Container(
                expand = True,
                padding=ft.Padding(10, 14, 10, 14),
                content = ft.Column(
                controls = [
                    ft.Row(
                        alignment = ft.MainAxisAlignment.CENTER,
                        spacing = 8,
                        controls = [
                            ft.Text(tasks_done, color = ft.Colors.ON_SURFACE_VARIANT, size=18),
                            ft.Icon(icon, color = icon_color, size=15),
                        ]
                    ),
                    ft.Text(text, color=ft.Colors.ON_SURFACE_VARIANT, size=12, no_wrap=True, max_lines=1)
                ],
                alignment = ft.MainAxisAlignment.CENTER,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing = 6
            ),
                border_radius = 14,
                border =ft.Border.all(1.2, ft.Colors.GREY),
            )
        total_tasks = len(tsk.tasks)
        total_completed = sum(1 for t in tsk.tasks if t.is_done)
        total_pending = total_tasks - total_completed
        card_5 = ft.Container(
            padding=18,
            border_radius=20,
            bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
            gradient=ft.LinearGradient(
                begin=ft.Alignment.TOP_RIGHT,
                end=ft.Alignment.BOTTOM_LEFT,
                colors=[
                    ft.Colors.with_opacity(0.12, "#7C4DFF"),
                    ft.Colors.SURFACE_CONTAINER_HIGH,
                ]
            ),
            content = ft.Column(
                controls = [
                    ft.Row(
                        controls = [
                            ft.Icon(ft.Icons.ANALYTICS, color = "#7C4DFF", size=15),
                            ft.Text('آمار کلی' , color=ft.Colors.ON_SURFACE_VARIANT, size=15),
                        ]
                    ),
                    ft.Row(
                        controls = [
                            all_stats(monthly_count, ft.Icons.CALENDAR_MONTH_ROUNDED, ft.Colors.BLUE, "این ماه"),
                            all_stats(total_pending, ft.Icons.ALARM_ROUNDED, ft.Colors.ORANGE, "در انتظار"),
                            all_stats(total_completed, ft.Icons.CHECK_CIRCLE_ROUNDED, "#7C4DFF", "انجام شده"),
                            all_stats(total_tasks, ft.Icons.CHECK_CIRCLE_ROUNDED, ft.Colors.GREEN, "کل تسکها")
                        ],
                        expand = True,
                        alignment = ft.MainAxisAlignment.SPACE_EVENLY
                    )
                ]
            )
        )
        return ft.Column(
            controls = [
                card_1,
                card_2,
                card_3,
                card_4,
                card_5
            ],
        )
    return ft.Column(
        scroll=ft.ScrollMode.AUTO,
        controls=[
            header,
            create_gamification_card(app_core),
        ],
        expand=True,
        spacing=10
    )