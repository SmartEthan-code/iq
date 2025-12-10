from nicegui import ui

ui.label('FWA AUTO TEST')
ui.button('Start',on_click=lambda: ui.notify('Button Pressed'))
ui.run()