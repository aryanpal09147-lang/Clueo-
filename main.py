from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.uix.image import Image
from kivy.core.image import Image as CoreImage
from io import BytesIO
from kivy.core.window import Window
from kivy.graphics import Color, RoundedRectangle
from kivy.metrics import dp
from kivy.clock import Clock
import urllib.request
import urllib.parse
import json
import html as html_lib

Window.clearcolor = (1, 1, 1, 1)

class ClueoApp(App):
    def build(self):
        main = BoxLayout()
        main.orientation = 'vertical'
        main.padding = dp(15)
        main.spacing = dp(10)
        main.add_widget(Label(text='', size_hint=(1, None), height=dp(40)))
        logo = BoxLayout()
        logo.orientation = 'horizontal'
        logo.size_hint = (1, None)
        logo.height = dp(50)
        logo.spacing = dp(10)
        cols = [(0.25, 0.5, 1, 1), (1, 0.2, 0.2, 1), (1, 0.7, 0, 1), (0.25, 0.5, 1, 1), (0, 0.7, 0.3, 1)]
        for i, ch in enumerate(["C", "L", "U", "E", "O"]):
            logo.add_widget(Label(text=ch, font_size=dp(28), bold=True, color=cols[i]))
        main.add_widget(logo)
        main.add_widget(Label(text='', size_hint=(1, None), height=dp(25)))
        self.content = BoxLayout(orientation='vertical', spacing=dp(10), size_hint=(1, 1))
        main.add_widget(self.content)
        self.last_result = "Show Results"
        self.last_search = ""
        self.last_textures = []
        self.show_home()
        bottom = BoxLayout(orientation='horizontal', spacing=dp(4), size_hint=(1, None), height=dp(60))
        self.b1 = Button(text='Home', font_size=dp(16), bold=True, background_color=(0.88, 0.94, 1, 1), color=(0.1, 0.3, 0.8, 1))
        self.b1.bind(on_press=self.go_home)
        bottom.add_widget(self.b1)
        self.b2 = Button(text='Search', font_size=dp(16), bold=True, background_color=(1, 1, 1, 1), color=(0.4, 0.4, 0.4, 1))
        self.b2.bind(on_press=self.search_click)
        bottom.add_widget(self.b2)
        self.b3 = Button(text='Notifications', font_size=dp(15), bold=True, background_color=(1, 1, 1, 1), color=(0.4, 0.4, 0.4, 1))
        self.b3.bind(on_press=self.go_noti)
        bottom.add_widget(self.b3)
        main.add_widget(bottom)
        try:
            from android import activity
            activity.bind(on_activity_result=self.on_voice_result)
        except:
            pass
        return main

    def voice_click(self, instance):
        try:
            from jnius import autoclass
            Intent = autoclass('android.content.Intent')
            RecognizerIntent = autoclass('android.speech.RecognizerIntent')
            PythonActivity = autoclass('org.kivy.android.PythonActivity')
            intent = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH)
            intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
            intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE, 'hi-IN')
            intent.putExtra(RecognizerIntent.EXTRA_PROMPT, 'Bolo bhai...')
            PythonActivity.mActivity.startActivityForResult(intent, 1001)
        except Exception as e:
            self.result.text = "Mic nahi khula: " + str(e)
            self.last_result = self.result.text

    def on_voice_result(self, request_code, result_code, intent):
        if request_code != 1001:
            return
        try:
            from jnius import autoclass
            RecognizerIntent = autoclass('android.speech.RecognizerIntent')
            results = intent.getStringArrayListExtra(RecognizerIntent.EXTRA_RESULTS)
            if results and results.size() > 0:
                spoken = str(results.get(0))
                Clock.schedule_once(lambda dt: self.voice_search(spoken), 0.2)
        except:
            pass

    def voice_search(self, spoken):
        self.show_home()
        self.search_box.text = spoken
        self.last_search = spoken
        self.do_search(None)

    def show_home(self):
        self.content.clear_widgets()
        box = BoxLayout(orientation='horizontal', size_hint=(1, None), height=dp(58), padding=[dp(20), dp(2), dp(10), dp(2)])
        with box.canvas.before:
            Color(0.94, 0.94, 0.94, 1)
            bg = RoundedRectangle(pos=box.pos, size=box.size, radius=[dp(30), dp(30), dp(30), dp(30)])
        def upd(a, b):
            bg.pos = box.pos
            bg.size = box.size
        box.bind(pos=upd, size=upd)
        self.search_box = TextInput(text=self.last_search, hint_text='Search...', font_size=dp(20), multiline=False, background_color=(0, 0, 0, 0), background_normal='', background_active='', foreground_color=(0, 0, 0, 1), hint_text_color=(0.45, 0.45, 0.45, 1))
        self.search_box.bind(on_text_validate=self.do_search)
        box.add_widget(self.search_box)
        mic = Button(text='Mic', font_size=dp(16), bold=True, size_hint=(None, 1), width=dp(60), background_color=(0.25, 0.5, 1, 1), color=(1, 1, 1, 1))
        mic.bind(on_press=self.voice_click)
        box.add_widget(mic)
        self.content.add_widget(box)
        self.result_box = BoxLayout(orientation='vertical', spacing=dp(10), size_hint_y=None, height=dp(500))
        self.img1 = Image(size_hint=(1, None), height=dp(0), opacity=0, allow_stretch=True, keep_ratio=True)
        self.img2 = Image(size_hint=(1, None), height=dp(0), opacity=0, allow_stretch=True, keep_ratio=True)
        self.img3 = Image(size_hint=(1, None), height=dp(0), opacity=0, allow_stretch=True, keep_ratio=True)
        self.result_box.add_widget(self.img1)
        self.result_box.add_widget(self.img2)
        self.result_box.add_widget(self.img3)
        if self.last_textures:
            for img, tex in zip([self.img1, self.img2, self.img3], self.last_textures):
                img.texture = tex
                img.height = dp(220)
                img.opacity = 1
        w = Window.width - dp(40)
        self.result = Label(text=self.last_result, font_size=dp(17), color=(0, 0, 0, 1), size_hint_y=None, text_size=(w, None), halign='left', valign='top')
        self.result.bind(texture_size=self.update_height)
        self.result_box.add_widget(self.result)
        sc = ScrollView(size_hint=(1, 1))
        sc.add_widget(self.result_box)
        self.content.add_widget(sc)

    def show_noti(self):
        self.content.clear_widgets()
        self.content.add_widget(Label(text='Notifications', font_size=dp(22), bold=True, color=(0, 0, 0, 1), size_hint=(1, None), height=dp(40), halign='left'))
        lst = BoxLayout(orientation='vertical', spacing=dp(12), size_hint_y=None, height=dp(400), padding=dp(5))
        lst.add_widget(Label(text='Welcome to Clueo! Free Engine ban raha hai!', font_size=dp(16), color=(0, 0, 0, 1), halign='left', size_hint_y=None, height=dp(60), text_size=(Window.width - dp(60), None)))
        lst.add_widget(Label(text='Mic aa gaya! Ab bol ke search karo.', font_size=dp(16), color=(0, 0, 0, 1), halign='left', size_hint_y=None, height=dp(60), text_size=(Window.width - dp(60), None)))
        sc = ScrollView(size_hint=(1, 1))
        sc.add_widget(lst)
        self.content.add_widget(sc)

    def update_height(self, instance, size):
        self.result.height = size[1] + dp(20)
        total = self.img1.height + self.img2.height + self.img3.height
        self.result_box.height = self.result.height + total + dp(40)

    def go_home(self, instance):
        self.show_home()
        self.b1.background_color = (0.88, 0.94, 1, 1)
        self.b1.color = (0.1, 0.3, 0.8, 1)
        self.b3.background_color = (1, 1, 1, 1)
        self.b3.color = (0.4, 0.4, 0.4, 1)

    def search_click(self, instance):
        typed = ""
        try:
            typed = self.search_box.text
        except:
            typed = self.last_search
        self.show_home()
        self.search_box.text = typed
        self.last_search = typed
        self.b1.background_color = (1, 1, 1, 1)
        self.b1.color = (0.4, 0.4, 0.4, 1)
        self.b3.background_color = (1, 1, 1, 1)
        self.b3.color = (0.4, 0.4, 0.4, 1)
        if self.search_box.text.strip() != "":
            self.do_search(instance)
        else:
            self.search_box.focus = True

    def go_noti(self, instance):
        self.show_noti()
        self.b3.background_color = (0.88, 0.94, 1, 1)
        self.b3.color = (0.1, 0.3, 0.8, 1)
        self.b1.background_color = (1, 1, 1, 1)
        self.b1.color = (0.4, 0.4, 0.4, 1)

    def load_photo(self, widget, url):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=12) as r:
                d = r.read()
            try:
                core = CoreImage(BytesIO(d), ext='jpg')
            except:
                core = CoreImage(BytesIO(d), ext='png')
            widget.texture = core.texture
            widget.height = dp(220)
            widget.opacity = 1
            return core.texture
        except:
            return None

    def clean_text(self, txt):
        out = ""
        skip = False
        for ch in txt:
            if ch == '<':
                skip = True
            elif ch == '>':
                skip = False
            elif not skip:
                out = out + ch
        return html_lib.unescape(out).strip()

    def get_web_results(self, query):
        try:
            q = urllib.parse.quote(query)
            url = 'https://html.duckduckgo.com/html/?q=' + q
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=12) as r:
                h = r.read().decode('utf-8', errors='ignore')
            res = []
            parts = h.split('result__a')
            for p in parts[1:6]:
                s = p.find('>')
                e = p.find('</a>')
                if s != -1 and e != -1:
                    t = self.clean_text(p[s+1:e])
                    if len(t) > 3:
                        res.append(t)
            return res
        except:
            return []

    def get_google_results(self, query):
        try:
            q = urllib.parse.quote(query)
            url = 'https://www.bing.com/search?q=' + q
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=12) as r:
                h = r.read().decode('utf-8', errors='ignore')
            res = []
            parts = h.split('<h2')
            for p in parts[1:6]:
                s = p.find('>')
                e = p.find('</h2>')
                if s != -1 and e != -1:
                    t = self.clean_text(p[s+1:e])
                    if len(t) > 3:
                        res.append(t)
            return res
        except:
            return []

    def do_search(self, instance):
        query = self.search_box.text.strip()
        self.last_search = query
        if query == "":
            self.result.text = "Pehle kuch likho to bhai!"
            self.last_result = self.result.text
            return
        self.result.text = "Searching for: " + query + "..."
        self.last_result = self.result.text
        self.result.halign = 'left'
        for im in [self.img1, self.img2, self.img3]:
            im.texture = None
            im.height = dp(0)
            im.opacity = 0
        self.last_textures = []
        try:
            name = urllib.parse.quote(query)
            final_text = ""
            try:
                url = "https://en.wikipedia.org/api/rest_v1/page/summary/" + name
                req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
                with urllib.request.urlopen(req, timeout=10) as r:
                    data = json.loads(r.read().decode('utf-8'))
                if 'extract' in data:
                    final_text = data.get('title', query).upper() + "\n\n" + data.get('extract', '')
                    photo_urls = []
                    if 'thumbnail' in data and 'source' in data['thumbnail']:
                        photo_urls.append(data['thumbnail']['source'])
                    try:
                        m_url = "https://en.wikipedia.org/api/rest_v1/page/media-list/" + name
                        reqm = urllib.request.Request(m_url, headers={'User-Agent': 'Mozilla/5.0'})
                        with urllib.request.urlopen(reqm, timeout=10) as rm:
                            mdata = json.loads(rm.read().decode('utf-8'))
                        if 'items' in mdata:
                            for it in mdata['items']:
                                if it.get('type') == 'image':
                                    src = it.get('srcset', [])
                                    if src:
                                        u = src[-1].get('src', '')
                                        if u and 'http' not in u:
                                            u = 'https:' + u
                                        if u and u not in photo_urls:
                                            photo_urls.append(u)
                                if len(photo_urls) >= 3:
                                    break
                    except:
                        pass
                    imgs = [self.img1, self.img2, self.img3]
                    for i in range(min(3, len(photo_urls))):
                        tex = self.load_photo(imgs[i], photo_urls[i])
                        if tex:
                            self.last_textures.append(tex)
                else:
                    final_text = query.upper() + "\n\nWikipedia par nahi mila."
            except:
                final_text = query.upper() + "\n\nWikipedia se nahi mila."
            web = self.get_web_results(query)
            if web:
                final_text = final_text + "\n\nWEB RESULTS\n"
                for i in range(len(web)):
                    final_text = final_text + "\n" + str(i+1) + ". " + web[i] + "\n"
            google = self.get_google_results(query)
            if google:
                final_text = final_text + "\n\nBING RESULTS\n"
                for i in range(len(google)):
                    final_text = final_text + "\n" + str(i+1) + ". " + google[i] + "\n"
            else:
                final_text = final_text + "\n\nBING RESULTS\nBing se nahi mila."
            self.result.text = final_text
            self.last_result = final_text
        except Exception as e:
            self.result.text = "Error: " + str(e)
            self.last_result = self.result.text

ClueoApp().run()
