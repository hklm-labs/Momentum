import flet as ft
def overdue_bottom_sheet(page: ft.Page, task):
    page.rtl = True
    # theme_color = "#7C4DFF"
    header = ft.Container(
        padding = ft.Padding(5, 10, 5, 5),
        content = ft.Column(
            controls = [
                ft.Icon(ft.Icons.RUNNING_WITH_ERRORS, color= 'Red'),
                ft.Text("زمان این کار گذشته!", color="red", size=15, weight=ft.FontWeight.BOLD),
                ft.Text(task.task_name, size=14, color=ft.Colors.ON_SURFACE_VARIANT, weight=ft.FontWeight.BOLD),
                ft.Row(
                    alignment = ft.MainAxisAlignment.CENTER,
                    controls = [
                        ft.Icon(ft.Icons.CALENDAR_MONTH, size=12),
                        ft.Text(f" تاریخ انجام:{task.task_date} ", size=14, color=ft.Colors.with_opacity(0.45,ft.Colors.ON_SURFACE)),
                        ]),
                ft.VerticalDivider(width=1, color=ft.Colors.with_opacity(0.15,ft.Colors.ON_SURFACE)),
                ft.Text('برای این کار چه اقدامی انجام میدی؟', color=ft.Colors.with_opacity(0.45,ft.Colors.ON_SURFACE))
            ],
            horizontal_alignment = ft.CrossAxisAlignment.CENTER,
            alignment = ft.MainAxisAlignment.CENTER
        )
    )
    def action_cards(icon_name, icon_color, title, text, bg_color):
       return ft.Container(
           rtl = True,
           bgcolor= bg_color,
            content = ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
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
                            action_cards(ft.Icons.CALENDAR_TODAY, "#8B5CF6", "برای امروز انجامش بده", 'این کار به لیست امروز منتقل می شود', bg_color='#30245F'),
                            action_cards(ft.Icons.CALENDAR_MONTH, "#8B5CF6", 'انتقال به تاریخ دیگه', 'زمان دیگه برای این کار انتخاب کن', bg_color='#30245F')
                    ]
                )
        )
    )
    page.show_dialog(bottom_sheet)
    page.update()
