import flet as ft
import datetime
from datetime import timedelta
def overdue_bottom_sheet(page: ft.Page, task, app_core, update_task_view):
    page.rtl = True
    header = ft.Container(
        padding = ft.Padding(5, 1, 5, 5),
        content = ft.Column(
            rtl = True,
            spacing = 4,
            controls = [
                ft.Container(
                    width = 40,
                    height = 4,
                    bgcolor = '#5b5668',
                    border_radius = 10,
                    padding = ft.Padding(0,10,0,18),
                    margin = ft.Margin.only(top=10, bottom=1.8)
                ),
                # ft.Icon(ft.Icons.RUNNING_WITH_ERRORS, color= 'Red'),
                ft.Row(
                    height = 45,
                    controls = [
                        ft.Text("زمان این کار گذشته:", color="red", size=15, weight=ft.FontWeight.BOLD),
                        ft.Text(f'"{task.task_name}"', size=14, color=ft.Colors.ON_SURFACE_VARIANT, weight=ft.FontWeight.BOLD, max_lines=1, no_wrap=True)
                    ],
                    alignment = ft.MainAxisAlignment.CENTER,
                    rtl = True
                ),
                ft.Row(
                    width = 400,
                    alignment = ft.MainAxisAlignment.CENTER,
                    controls = [
                        ft.Icon(ft.Icons.CALENDAR_MONTH, size=12, color='#50293b'),
                        ft.Text(f" تاریخ انجام:{task.task_date} ", size=14, color=ft.Colors.with_opacity(0.45,ft.Colors.ON_SURFACE)),
                        ft.Divider(height=1, color=ft.Colors.with_opacity(0.15, ft.Colors.ON_SURFACE)),
                        ]),
                ft.Text('برای این کار چه اقدامی انجام میدی؟', color=ft.Colors.with_opacity(0.45,ft.Colors.ON_SURFACE))
            ],
            horizontal_alignment = ft.CrossAxisAlignment.CENTER,
            alignment = ft.MainAxisAlignment.CENTER
        )
    )
    def action_cards(icon_name, icon_color, title, text, bg_color, border_color, on_click):
       return ft.Container(
           padding = ft.Padding.symmetric(
               horizontal = 18,
               vertical = 12
           ),
           border=ft.Border.all(1.5, border_color),
           border_radius = 12,
           rtl = True,
           ink = True,
           bgcolor= bg_color,
           on_click= on_click,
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
                    ),
                    ft.Icon(ft.Icons.CHEVRON_LEFT, color=ft.Colors.ON_SURFACE_VARIANT)
                ]
            ),
        )
    def set_today(e):
        today_str = str(datetime.date.today())
        task.task_date = today_str
        page.update()
        bottom_sheet.open = False
        update_task_view()
    def change_date(e):
        def on_change_date(e):
            if date_picker.value is not None:
                corrected_date = date_picker.value + timedelta(days=1)
                selected_str = str(corrected_date).split()[0]
                task.task_date = selected_str
                bottom_sheet.open = False
                update_task_view()
                page.update()
        date_picker = ft.DatePicker(
            on_change = on_change_date
        )
        page.overlay.append(date_picker)
        date_picker.open = True
        page.update()
        bottom_sheet.open = False
    def del_task(e):
        app_core.delete_task(task.task_id)
        bottom_sheet.open = False
        update_task_view()
    bottom_sheet = ft.BottomSheet(
        ft.Container(
            content =
                ft.Column(
                    controls = [
                        header,
                            action_cards(ft.Icons.CALENDAR_TODAY, "#8B5CF6", "برای امروز انجامش بده", 'این کار به لیست امروز منتقل می شود', '#30245F', "#4a3a82", set_today),
                            action_cards(ft.Icons.CALENDAR_MONTH, "#8B5CF6", 'انتقال به تاریخ دیگه', 'زمان دیگه برای این کار انتخاب کن', '#30245F', "#4a3a82", change_date),
                            action_cards(ft.Icons.DELETE, 'red', 'حذفش کن', "این کار برای همیشه حذف میشه", '#4e2c3a', '#50293b', del_task)
                    ]
                )
        ),
        bgcolor='#232031'
    )
    page.show_dialog(bottom_sheet)
    page.update()
