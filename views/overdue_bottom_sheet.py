import flet as ft
def overdue_bottom_sheet(page: ft.Page, task):
    page.rtl = True
    header = ft.Container(
        padding = ft.Padding(5, 1, 5, 5),
        content = ft.Column(
            rtl = True,
            controls = [
                ft.Icon(ft.Icons.RUNNING_WITH_ERRORS, color= 'Red'),
                ft.Text("زمان این کار گذشته!", color="red", size=15, weight=ft.FontWeight.BOLD),
                ft.Text(task.task_name, size=14, color=ft.Colors.ON_SURFACE_VARIANT, weight=ft.FontWeight.BOLD),
                ft.Row(
                    alignment = ft.MainAxisAlignment.CENTER,
                    controls = [
                        ft.Icon(ft.Icons.CALENDAR_MONTH, size=12),
                        ft.Text(f" تاریخ انجام:{task.task_date} ", size=14, color=ft.Colors.with_opacity(0.45,ft.Colors.ON_SURFACE)),
                        ft.VerticalDivider(width=1, color=ft.Colors.with_opacity(0.15, ft.Colors.ON_SURFACE)),
                        ]),
                ft.Text('برای این کار چه اقدامی انجام میدی؟', color=ft.Colors.with_opacity(0.45,ft.Colors.ON_SURFACE))
            ],
            horizontal_alignment = ft.CrossAxisAlignment.CENTER,
            alignment = ft.MainAxisAlignment.CENTER
        )
    )
    def action_cards(icon_name, icon_color, title, text, bg_color):
       return ft.Container(
           padding = ft.Padding.symmetric(
               horizontal = 18,
               vertical = 12
           ),
           border=ft.Border.all(1.5, "#4a3a82"),
           border_radius = 12,
           rtl = True,
           bgcolor= bg_color,
            content = ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                controls = [
                    ft.Row(
                        controls = [
                            ft.Container(
                                content =  ft.Icon(icon_name, color=icon_color, size=22),
                                padding = ft.Padding.only(left=10)
                            ),
                            ft.Column(
                                controls=[
                                    ft.Text(title, size=15, color=ft.Colors.ON_SURFACE_VARIANT, weight=ft.FontWeight.BOLD),
                                    ft.Text(text, size=10.2, color='gray')
                                ],
                                horizontal_alignment=ft.CrossAxisAlignment.START,
                            ),
                        ],
                        # spacing = 12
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
                            action_cards(ft.Icons.CALENDAR_MONTH, "#8B5CF6", 'انتقال به تاریخ دیگه', 'زمان دیگه برای این کار انتخاب کن', bg_color='#30245F'),
                            action_cards(ft.Icons.DELETE, 'red', 'حذفش کن', "این کار برای همیشه حذف میشه", bg_color=ft.LinearGradient(begin=ft.Alignment.TOP_RIGHT,end=ft.Alignment.BOTTOM_LEFT,colors=[ft.Colors.with_opacity(0.08, "#7C4DFF"),ft.Colors.SURFACE_CONTAINER_HIGH]))
                    ]
                )
        )
    )
    page.show_dialog(bottom_sheet)
    page.update()
