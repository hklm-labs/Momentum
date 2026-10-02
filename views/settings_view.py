import flet as ft
import textwrap
def settings_view(page: ft.Page, app_core):
    def clear_all_tasks(e):
        def confirm_clear(e_confirm):
            app_core.clear_tasks()
            app_core.save_task_to_json()
            clear_dialog.open = False
            page.snack_bar = ft.SnackBar(ft.Text('تمامی کارها با موفقیت حذف شدن'), bgcolor='green')
            page.snack_bar.open = True
            page.update()

        def cancel_clear(e_cancel):
            clear_dialog.open = False
            page.update()

        clear_dialog = ft.AlertDialog(
            rtl=True,
            title=ft.Text('هشدار!'),
            content=ft.Text('با تایید کردن این پنجره تمام کارهای ذخیره شده حذف خواهند شد'),
            actions=[
                ft.TextButton("تایید حذف", on_click=confirm_clear, style=ft.ButtonStyle(color="red")),
                ft.TextButton("لغو", on_click=cancel_clear, style=ft.ButtonStyle(color="green")),
            ],
            actions_alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        )
        page.overlay.append(clear_dialog)
        clear_dialog.open = True
        page.update()

    def toggle_theme(e):
        page.theme_mode = ft.ThemeMode.DARK if page.theme_mode == ft.ThemeMode.LIGHT else ft.ThemeMode.LIGHT
        page.theme_transition_time = 300
        page.update()
    def about_us_button(e):
        page.show_dialog(about_us)
        page.update()

    async def open_support(e):
        await ft.UrlLauncher().launch_url("https://flet.dev")
    about_us = ft.BottomSheet(
        content =
        ft.Container(
            content = ft.Column(
                alignment=ft.MainAxisAlignment.CENTER,
                horizontal_alignment = ft.CrossAxisAlignment.CENTER,
                controls = [
                    # ft.Column(
                    #     alignment=ft.MainAxisAlignment.CENTER,
                    #     horizontal_alignment = ft.CrossAxisAlignment.CENTER,
                    #     controls = [
                            # ft.Container(
                            #     ft.Icon(ft.Icons.INFO, size=55),
                            #     alignment=ft.Alignment.CENTER,
                            #     border=ft.Border.all(1.5, color="#7C4DFF"),
                            #     border_radius=25,
                            #     shape=ft.BoxShape.CIRCLE,
                            #     margin=ft.Margin.only(top=12)
                            # ),
                    ft.Text(
                        "درباره ما",
                        color=ft.Colors.ON_SURFACE_VARIANT,
                        size=18,
                        margin=ft.Margin.only(top=9)

                    ),
                    ft.Container(
                        padding=ft.Padding.all(10),
                        border = ft.Border.all(1, color="#7C4DFF"),
                        border_radius = 15,
                        bgcolor = "gray",
                        content =
                        ft.Text(
                            textwrap.dedent("""
                            این برنامه توسط برنامه نویس های مستقل ساخته شده است
                            برای حمایت از نرم افزار ما و اضافه کردن ویژگی های جدید لطفا در بخش نظرات
                            5 ستاره بدید و نظرات خودتون رو بگید
                            اگه براتون ممکنه حمایت مالی خیلی کمک می کنه:)

                            با تشکر از همه هوش مصنوعی هایی که مارا در ساخت این برنامه یاری کردند
                            """).strip(),
                            rtl = True,
                            expand = True,
                            size = 13.5
                        ),
                    ),
                    ft.Column(
                        controls = [
                            ft.Container(
                                expand=True,
                                content=ft.Row(
                                    expand = True,
                                    rtl = True,
                                    controls=[
                                        ft.Icon(ft.Icons.EMAIL),
                                        ft.Column(expand = True,controls=[
                                            ft.Text('ایمیل'),
                                            ft.Text('@hklmlabs@gmail.com')
                                        ]),
                                        ft.Icon(ft.Icons.CHEVRON_RIGHT)
                                    ]
                                )
                            ),
                            ft.Container(
                                expand = True,
                                content=ft.Row(
                                    expand = True,
                                    rtl = True,
                                    controls=[
                                        ft.Icon(ft.Icons.FAVORITE),
                                        ft.Column(expand = True, controls=[
                                            ft.Text('گیت هاب'),
                                            ft.Text('https://linktogithub')
                                        ]),
                                        ft.Icon(ft.Icons.CHEVRON_RIGHT)
                                    ]
                                )
                            ),
                        ]
                    ),
                    ft.Row(
                        expand = True,
                        controls = [
                            ft.Button(
                                icon= ft.Icon(ft.Icons.FAVORITE, color='white'),
                                content='پشتیبانی',
                                on_click = open_support,
                                color='white',
                                bgcolor="#7C4DFF",
                                expand = True
                            ),
                            ft.Button(
                                icon= ft.Icon(ft.Icons.MONEY, color='white'),
                                content='درگاه حمایت مالی',
                                color = 'white',
                                bgcolor = "#7C4DFF",
                                expand = True,
                            )
                        ]
                    )
                ]
            )
        )
    )



    def create_card(title, subtitle, icon, icon_color, icon_bg, trailing=None, disabled=False, on_click=None):
        return ft.Container(
            content=ft.Row(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Container(
                                content=ft.Icon(icon, color=icon_color, size=22),
                                bgcolor=icon_bg,
                                shape=ft.BoxShape.CIRCLE,
                                width=42,
                                height=42,
                                alignment=ft.Alignment.CENTER
                            ),
                            ft.Column(
                                controls=[
                                    ft.Text(title, size=15, weight=ft.FontWeight.BOLD,
                                            color=ft.Colors.ON_SURFACE if not disabled else ft.Colors.ON_SURFACE_VARIANT),
                                    ft.Text(subtitle, size=11,
                                            color=ft.Colors.ON_SURFACE_VARIANT if not disabled else ft.Colors.OUTLINE),
                                ],
                                spacing=2,
                                tight=True
                            ),
                        ],
                        spacing=10,
                        tight=True,
                    ),
                    ft.Container(
                        content=trailing if trailing else ft.Icon(ft.Icons.CHEVRON_LEFT,
                        color=ft.Colors.ON_SURFACE_VARIANT if not disabled else ft.Colors.OUTLINE),
                        padding=ft.Padding.only(left=5)
                    )
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.CENTER
            ),
            bgcolor=ft.Colors.SURFACE_CONTAINER_LOW,
            border_radius=14,
            padding=ft.Padding.all(12),
            disabled=disabled,
            ink=True if on_click else False,
            on_click=on_click if not disabled else None
        )

    return ft.Container(
        content=ft.Column(
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Text('شخصی سازی برنامه', size=18, weight=ft.FontWeight.BOLD, color=ft.Colors.ON_SURFACE,),


                ft.Column(
                    controls=[
                        create_card('تنظیم حالت ظاهر', "انتخاب بین حالت دارک مود و لایت مود",
                                    ft.Icons.DARK_MODE_OUTLINED, "#7C4DFF", ft.Colors.SURFACE_CONTAINER_HIGHEST,
                                    trailing=ft.Switch(value=page.theme_mode == ft.ThemeMode.DARK,
                                                       on_change=toggle_theme, active_color='#7C4DFF')),

                        create_card("تغییر تم رنگی", "انتخاب رنگ و تم دلخواه برای برنامه",
                                    ft.Icons.PALETTE_OUTLINED, "#7C4DFF", ft.Colors.SURFACE_CONTAINER_HIGHEST,
                                    on_click=lambda e: print("تم")),

                        create_card("اتصال به تقویم گوگل", "همگام‌سازی تسک‌ها با Google Calendar",
                                    ft.Icons.CALENDAR_MONTH, "#7C4DFF", ft.Colors.SURFACE_CONTAINER_HIGHEST,
                                    disabled=True),

                        create_card("تنظیم آهنگ آلارم", "انتخاب آهنگ زنگ برای یادآورها",
                                    ft.Icons.NOTIFICATIONS_OUTLINED, "#7C4DFF", ft.Colors.SURFACE_CONTAINER_HIGHEST,
                                    on_click=lambda e: print("آلارم")),

                        create_card("حذف تمام کارها", "حذف کردن تمام کارهای ذخیره شده در سیستم",
                                    ft.Icons.DELETE, "#E53935", ft.Colors.SURFACE_CONTAINER_HIGHEST,
                                    on_click=clear_all_tasks),

                        create_card("درباره ما", "ارتباط با ما و گزارش مشکلات",
                                    ft.Icons.INFO, "#7C4DFF", ft.Colors.SURFACE_CONTAINER_HIGHEST,
                                    on_click= about_us_button),

                        create_card("امتیاز دادن به ما", "با امتیاز دادن از نرم افزار ما حمایت کنید :)",
                                    ft.Icons.STAR, "#7C4DFF", ft.Colors.SURFACE_CONTAINER_HIGHEST,
                                    on_click=lambda e: print("امتیاز")),
                    ],
                    spacing=10,
                    scroll=ft.ScrollMode.AUTO,
                )
            ],
            alignment=ft.MainAxisAlignment.START,
            spacing=15
        ),
        padding=15,
        expand=True,
    )