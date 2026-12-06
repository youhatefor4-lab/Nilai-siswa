import json
import os
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.uix.popup import Popup
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.metrics import dp

DATA_FILE = os.path.join(os.path.expanduser('~'), 'data_siswa.json')

BOBOT = {'kehadiran': 0.10, 'quiz': 0.30, 'ujian': 0.60}

def hitung_nilai_akhir(kehadiran, quiz, ujian):
    return round(kehadiran * BOBOT['kehadiran']
               + quiz       * BOBOT['quiz']
               + ujian      * BOBOT['ujian'], 2)

def konversi_grade(nilai):
    if nilai >= 85: return 'A'
    if nilai >= 75: return 'B'
    if nilai >= 65: return 'C'
    if nilai >= 55: return 'D'
    return 'E'

def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, 'r') as f:
                return json.load(f)
        except Exception:
            return []
    return []

def save_data(data):
    with open(DATA_FILE, 'w') as f:
        json.dump(data, f, indent=2)

# ------------------- SCREEN INPUT -------------------
class InputScreen(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        layout = BoxLayout(orientation='vertical', padding=dp(15), spacing=dp(10))

        layout.add_widget(Label(text='[b]Input Nilai Siswa[/b]',
                                markup=True, font_size=dp(22),
                                size_hint=(1, 0.12)))

        form = GridLayout(cols=2, spacing=dp(10), size_hint=(1, 0.55))

        form.add_widget(Label(text='Nama Siswa:'))
        self.nama = TextInput(multiline=False)
        form.add_widget(self.nama)

        form.add_widget(Label(text='Kehadiran (0-100):'))
        self.kehadiran = TextInput(multiline=False, input_filter='float')
        form.add_widget(self.kehadiran)

        form.add_widget(Label(text='Nilai Quiz (0-100):'))
        self.quiz = TextInput(multiline=False, input_filter='float')
        form.add_widget(self.quiz)

        form.add_widget(Label(text='Nilai Ujian (0-100):'))
        self.ujian = TextInput(multiline=False, input_filter='float')
        form.add_widget(self.ujian)

        layout.add_widget(form)

        buttons = BoxLayout(size_hint=(1, 0.13), spacing=dp(10))
        btn_simpan = Button(text='Simpan', background_color=(0.2, 0.7, 0.3, 1))
        btn_simpan.bind(on_press=self.simpan)
        buttons.add_widget(btn_simpan)

        btn_lihat = Button(text='Lihat Data', background_color=(0.2, 0.5, 0.8, 1))
        btn_lihat.bind(on_press=lambda x: setattr(self.manager, 'current', 'list'))
        buttons.add_widget(btn_lihat)

        layout.add_widget(buttons)

        self.status = Label(text='', size_hint=(1, 0.1))
        layout.add_widget(self.status)

        self.add_widget(layout)

    def simpan(self, instance):
        try:
            nama = self.nama.text.strip()
            if not nama:
                raise ValueError('Nama tidak boleh kosong')
            kehadiran = float(self.kehadiran.text)
            quiz      = float(self.quiz.text)
            ujian     = float(self.ujian.text)

            for lbl, val in [('Kehadiran', kehadiran), ('Quiz', quiz), ('Ujian', ujian)]:
                if not (0 <= val <= 100):
                    raise ValueError(f'{lbl} harus 0-100')

            nilai_rapor = hitung_nilai_akhir(kehadiran, quiz, ujian)
            grade       = konversi_grade(nilai_rapor)

            data = load_data()
            data.append({
                'nama': nama,
                'kehadiran': kehadiran,
                'quiz': quiz,
                'ujian': ujian,
                'nilai_rapor': nilai_rapor,
                'grade': grade
            })
            save_data(data)

            self.status.text = f'✓ Tersimpan! Rapor {nama}: {nilai_rapor} ({grade})'
            self.status.color = (0.2, 0.8, 0.3, 1)

            self.nama.text = ''
            self.kehadiran.text = ''
            self.quiz.text = ''
            self.ujian.text = ''
        except ValueError as e:
            self.status.text = f'✗ Error: {e}'
            self.status.color = (1, 0.3, 0.3, 1)

# ------------------- SCREEN LIST -------------------
class ListScreen(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        layout = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(8))

        header = BoxLayout(size_hint=(1, 0.1), spacing=dp(5))
        btn_back = Button(text='< Kembali', size_hint=(0.3, 1))
        btn_back.bind(on_press=lambda x: setattr(self.manager, 'current', 'input'))
        header.add_widget(btn_back)
        header.add_widget(Label(text='[b]Data Nilai Siswa[/b]',
                                markup=True, font_size=dp(18)))
        layout.add_widget(header)

        self.scroll = ScrollView(size_hint=(1, 0.82))
        self.container = GridLayout(cols=1, spacing=dp(5), size_hint_y=None)
        self.container.bind(minimum_height=self.container.setter('height'))
        self.scroll.add_widget(self.container)
        layout.add_widget(self.scroll)

        btn_clear = Button(text='Hapus Semua Data',
                           size_hint=(1, 0.08),
                           background_color=(0.8, 0.3, 0.3, 1))
        btn_clear.bind(on_press=self.confirm_clear)
        layout.add_widget(btn_clear)

        self.add_widget(layout)

    def on_pre_enter(self, *args):
        self.refresh_list()

    def refresh_list(self):
        self.container.clear_widgets()
        data = load_data()
        if not data:
            self.container.add_widget(
                Label(text='Belum ada data siswa', size_hint_y=None, height=dp(50)))
            return

        # Header tabel
        head = BoxLayout(size_hint_y=None, height=dp(38), spacing=dp(3))
        for txt, w in [('Nama',0.35),('Khd',0.12),('Qz',0.12),
                       ('Uj',0.12),('Rapor',0.15),('Gr',0.14)]:
            head.add_widget(Label(text=f'[b]{txt}[/b]', markup=True,
                                  size_hint_x=w, font_size=dp(13)))
        self.container.add_widget(head)

        for s in data:
            row = BoxLayout(size_hint_y=None, height=dp(36), spacing=dp(3))
            row.add_widget(Label(text=s['nama'], size_hint_x=0.35,
                                 font_size=dp(13), shorten=True))
            row.add_widget(Label(text=f"{s['kehadiran']:.0f}", size_hint_x=0.12))
            row.add_widget(Label(text=f"{s['quiz']:.0f}", size_hint_x=0.12))
            row.add_widget(Label(text=f"{s['ujian']:.0f}", size_hint_x=0.12))
            row.add_widget(Label(text=f"{s['nilai_rapor']:.1f}", size_hint_x=0.15))

            color = {'A':(0.2,0.8,0.3,1),'B':(0.5,0.8,0.2,1),
                     'C':(0.9,0.8,0.2,1),'D':(0.9,0.5,0.2,1),
                     'E':(0.9,0.2,0.2,1)}.get(s['grade'],(1,1,1,1))
            row.add_widget(Label(text=s['grade'], color=color,
                                 bold=True, size_hint_x=0.14))
            self.container.add_widget(row)

    def confirm_clear(self, instance):
        box = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))
        box.add_widget(Label(text='Hapus semua data siswa?'))
        btns = BoxLayout(size_hint=(1, 0.5), spacing=dp(10))
        popup = Popup(title='Konfirmasi', content=box, size_hint=(0.75, 0.3))

        yes = Button(text='Ya')
        yes.bind(on_press=lambda x: (save_data([]), self.refresh_list(), popup.dismiss()))
        no = Button(text='Tidak')
        no.bind(on_press=popup.dismiss)

        btns.add_widget(yes)
        btns.add_widget(no)
        box.add_widget(btns)
        popup.open()

# ------------------- APP -------------------
class NilaiApp(App):
    def build(self):
        self.title = 'Pengolahan Nilai Siswa'
        sm = ScreenManager()
        sm.add_widget(InputScreen(name='input'))
        sm.add_widget(ListScreen(name='list'))
        return sm

if __name__ == '__main__':
    NilaiApp().run()