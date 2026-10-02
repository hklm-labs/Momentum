import flet as ft
import datetime
def weekly_details(page:ft.Page, app_core):
    today = datetime.date.today()
    today_weekday = today.weekday()
    days_since_saturday = (today_weekday - 5) % 7
    saturday_of_this_week = today - datetime.timedelta(days=days_since_saturday)
    weekdays = [
        {"label": "شنبه", "index": 5},
        {"label": "یکشنبه", "index": 6},
        {"label": "دوشنبه", "index": 0},
        {"label": "سه شنبه", "index": 1},
        {"label": "چهارشنبه", "index": 2},
        {"label": "پنجشنبه", "index": 3},
        {"label": "جمعه", "index": 4},
    ]
    rows = []
    total_done = 0
    total_tasks = 0
    best_day = None
    best_count = -1
    for day in weekdays:
        idx = day["index"]
        date_of_day = saturday_of_this_week + datetime.timedelta(
            days=idx - 5 if idx >= 5 else idx + 2
        )
        date_str = str(date_of_day)
        day_tasks = [t for t in app_core.tasks if t.completed_date == date_str]
        done = sum (1 for t in day_tasks if t.is_done)
        total = len(day_tasks)
        total_done += done
        total_tasks += total
        if done > best_count and total > 0:
           best_count = done
           best_day = day["label"]
        is_today = date_str == str(today)
        ratio = done / total if total >0 else 0

        bar_height = 100
        bar_width = 25
        min_fill = 4
        fill_height = max(bar_height * ratio, min_fill) if total > 0 else min_fill
        bar_color = "#FF9100" if is_today else "#7C4DFF"
        if total == 0:
            bar_color = ft.Colors.ON_SURFACE_VARIANT
        bar_fill = ft.Container(
            width = bar_width,
            height = fill_height,
            bgcolor = bar_color,
            border_radius=ft.BorderRadius.only(top_left=6, top_right=6),
            animate=ft.Animation(500, ft.AnimationCurve.EASE_OUT),
        )
        bar_track = ft.Container(
            width = bar_width,
            height = bar_height,
            alignment = ft.Alignment.BOTTOM_CENTER,
            content = bar_fill,
            border_radius = ft.BorderRadius.only(top_left=6, top_right=6),
            bgcolor = ft.Colors.with_opacity(0.06, ft.Colors.ON_SURFACE),
            )
        rows.append(
            ft.Container(
                expand = True,
                content =
                ft.Column(
                    controls = [
                        ft.Text(
                            f"{done}",
                            size=11,
                            weight=ft.FontWeight.BOLD,
                            color=ft.Colors.ON_SURFACE if is_today else ft.Colors.ON_SURFACE_VARIANT,
                        ),
                        bar_track,
                        ft.Text(
                            day["label"],
                            size = 10.4,
                            weight = ft.FontWeight.BOLD if is_today else ft.FontWeight.NORMAL,
                        )
                    ],
                    horizontal_alignment = ft.CrossAxisAlignment.CENTER
                )

            )
        )
        overall_ratio = (total_done / total_tasks * 100) if total_tasks > 0 else 0
        percentage_text = f"{overall_ratio:.0f}%"
        xp_map = {"بالا": 30, "متوسط": 20, "پایین": 10}
        saturday_str = str(saturday_of_this_week)
        friday_str = str(saturday_of_this_week + datetime.timedelta(days=6))
        weekly_xp = 0
        for task in app_core.tasks:
            if (task.is_done
                    and task.completed_date
                    and saturday_str <= task.completed_date <= friday_str):
                weekly_xp += xp_map.get(task.task_pio, 0)
    chart_row = ft.Container(
        padding = ft.Padding.only(top=7),
        border_radius = 10,
        border = ft.Border.all(1.5, "#7C4DFF"),
        gradient=ft.LinearGradient(
            begin=ft.Alignment.TOP_RIGHT,
            end=ft.Alignment.BOTTOM_LEFT,
            colors=[
                ft.Colors.with_opacity(0.08, "#7C4DFF"),
                ft.Colors.SURFACE_CONTAINER_HIGH,
            ]
        ),
        margin = ft.Margin.only(top=12),
        content = ft.Row(
            alignment=ft.MainAxisAlignment.CENTER,
            expand = True,
            controls = rows,
            rtl = True
        )
    )
    def this_week_stats(title, icon, icon_color, data, data_color):
        return ft.Container(
            expand = True,
            border = ft.Border.all(1.5, "#7C4DFF"),
            border_radius = 10,
            gradient=ft.LinearGradient(
                begin=ft.Alignment.TOP_RIGHT,
                end=ft.Alignment.BOTTOM_LEFT,
                colors=[
                    ft.Colors.with_opacity(0.08, "#7C4DFF"),
                    ft.Colors.SURFACE_CONTAINER_HIGH,
                ]
            ),
            content=ft.Column(
                horizontal_alignment = ft.CrossAxisAlignment.CENTER,
                expand = True,
                controls = [
                    ft.Row(controls = [
                        ft.Text(title, color=ft.Colors.ON_SURFACE_VARIANT, size=14.5, weight=ft.FontWeight.BOLD),
                        ft.Icon(icon, icon_color, size=14),
                    ],
                    alignment = ft.MainAxisAlignment.CENTER,
                    spacing = 3
                    ),
                    ft.Text(
                        data,
                        size = 13.4,
                        color = data_color
                    )
                ]
            )
        )
    week_sheet = ft.BottomSheet(
        content = ft.Container(
            ft.Column(
                controls = [
                    ft.Row( controls = [ft.Icon(ft.Icons.ASSIGNMENT, size=13, color="#7C4DFF"),
                    ft.Text("آمار هفتگی", size=14, margin = ft.Margin.only(top=10))], alignment = ft.MainAxisAlignment.CENTER, rtl=True),
                    chart_row,
                    ft.Divider(height=10, color=ft.Colors.ON_SURFACE_VARIANT),
                    ft.Column(
                        controls = [
                            ft.Row( controls = [
                                this_week_stats("بهترین روز", icon=ft.Icons.STAR_ROUNDED, icon_color=ft.Colors.AMBER_400, data=best_day or "-", data_color='white'),
                                this_week_stats("نرخ موفقیت", icon=ft.Icons.PERCENT,icon_color=ft.Colors.GREEN, data=f"{int(overall_ratio)}%",data_color="GREEN"),
                            ]),
                            ft.Row(
                                controls = [
                                    this_week_stats("تعداد کار انجام شده", icon=ft.Icons.TRENDING_UP,icon_color=ft.Colors.BLUE, data=total_done, data_color='BLUE'),
                                    this_week_stats("xp", icon=ft.Icons.MILITARY_TECH,icon_color=ft.Colors.PURPLE, data=weekly_xp,data_color='#FFD700'),
                                ])
                        ]
                    )
                ],
                horizontal_alignment = ft.CrossAxisAlignment.CENTER,
                margin = 10,
            )
        )
    )
    page.show_dialog(week_sheet)