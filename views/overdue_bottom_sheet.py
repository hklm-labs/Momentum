import flet as ft
def overdue_bottom_sheet(page: ft.Page, task):
    theme_color = "#7C4DFF"
    header = ft.Container(
        content = ft.Column(
            controls = [
                ft.Icon(ft.Icons.HOURGLASS_EMPTY),
                ft.Text("زمان این کار گذشته!" , color="red", size=15, weight=ft.FontWeight.BOLD),
                ft.Text(task.task_name, size=14, color=ft.Colors.ON_SURFACE_VARIANT, weight=ft.FontWeight.BOLD),
                ft.Text(f"تاریخ انجام:{task.task_date} ", size=12, color='gray'),
                ft.VerticalDivider(width=1, color=ft.Colors.with_opacity(0.15,ft.Colors.ON_SURFACE))
            ],
            alignment = ft.MainAxisAlignment.CENTER
        )
    )
    def action_cards(icon_name, icon_color, title, text, bg_color):
       return ft.Container(
           bgcolor= bg_color,
            content = ft.Row(
                controls = [
                    ft.Icon(icon_name, color = icon_color, size= 22),
                    ft.Column(
                        controls = [
                            ft.Text(title, size=17, color=ft.Colors.ON_SURFACE_VARIANT, weight=ft.FontWeight.BOLD),
                            ft.Text(text, size=12, color='gray')
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    ft.Icon(ft.Icons.CHEVRON_LEFT, color=ft.Colors.ON_SURFACE_VARIANT)
                ]
            ),
        )
    bottom_sheet = ft.BottomSheet(
        ft.Container(
            content =
                ft.Column(
                    controls = [
                        header,
                        ft.Row(
                            controls = [
                            action_cards(ft.Icons.CALENDAR_TODAY, theme_color, "برای امروز انجامش بده", 'این کار به لیست امروز منتقل می شود', bg_color=theme_color),
                            action_cards(ft.Icons.CALENDAR_MONTH, theme_color, 'انتقال به تاریخ دیگه', 'زمان دیگه برای این کار انتخاب کن', bg_color=theme_color)
                        ])
                    ]
                )
        )
    )
    page.show_dialog(bottom_sheet)
    page.update()
