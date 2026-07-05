from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtMultimedia import*
from PyQt5.QtBluetooth import *
from PyQt5.QtMultimediaWidgets import QVideoWidget
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *
from random import randint
import wikipedia as wiki
from gtts import gTTS
import speech_recognition as sR
import pyttsx3 as p3
from playsound import playsound
import sys
import os 
from time import sleep
from datetime import datetime
from signal import *
from re import *
import socket
# import openai
# Do NOT store API keys in source. Set `OPENAI_API_KEY` in environment instead.
# Example: export OPENAI_API_KEY="your_api_key_here"
app=QApplication (sys.argv)
app.setApplicationName("B-rob")
app.setApplicationDisplayName("B-rob")
app.setWindowIcon(QIcon(r"C:\Users\Bemnet\Documents\Documents\Pydroid3\B-rob\Images\B.jpg"))
css=open(r"C:\Users\Bemnet\Documents\Documents\Pydroid3\Stylesheet1.qss","r")
sheet=f"""{css.read()}"""
app.setStyleSheet(sheet)
class _Bar(QtWidgets.QWidget):
    clickedValue = QtCore.pyqtSignal(int)
    def __init__(self, steps, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setSizePolicy(
            QtWidgets.QSizePolicy.MinimumExpanding,
            QtWidgets.QSizePolicy.MinimumExpanding
        )
        if isinstance(steps, list):
            self.n_steps = len(steps)
            self.steps = steps
        elif isinstance(steps, int):
            self.n_steps = steps
            self.steps = ['blue'] * steps
        else:
            raise TypeError('steps must be a list or int')
        self._bar_solid_percent = 0.8
        self._background_color = QtGui.QColor('black')
        self._padding = 0 
    def paintEvent(self, e):
        painter = QtGui.QPainter(self)
        brush = QtGui.QBrush()
        brush.setColor(self._background_color)
        brush.setStyle(Qt.SolidPattern)
        rect = QtCore.QRect(0, 0, painter.device().width(), painter.device().height())
        painter.fillRect(rect, brush)
        parent = self.parent()
        vmin, vmax = parent.minimum(), parent.maximum()
        value = parent.value()
        d_height = painter.device().height() - (self._padding * 2)
        d_width = painter.device().width() - (self._padding * 2)
        step_size = d_height / self.n_steps
        bar_height = step_size * self._bar_solid_percent
        bar_spacer = step_size * (1 - self._bar_solid_percent) / 2
        pc = (value - vmin) / (vmax - vmin)
        n_steps_to_draw = int(pc * self.n_steps)
        for n in range(n_steps_to_draw):
            brush.setColor(QtGui.QColor(self.steps[n]))
            rect = QtCore.QRect(
                self._padding,
                int(self._padding + d_height - ((1 + n) * step_size) + bar_spacer),
                int(d_width),
                int(bar_height)
            )
            painter.fillRect(rect, brush)
        painter.end()
    def sizeHint(self):
        return QtCore.QSize(40, 120)
    def _trigger_refresh(self):
        self.update()
    def _calculate_clicked_value(self, e):
        parent = self.parent()
        vmin, vmax = parent.minimum(), parent.maximum()
        d_height = self.size().height() + (self._padding * 2)
        step_size = d_height / self.n_steps
        click_y = e.y() - self._padding - step_size / 2
        pc = (d_height - click_y) / d_height
        value = vmin + pc * (vmax - vmin)
        self.clickedValue.emit(value)
    def mouseMoveEvent(self, e):
        self._calculate_clicked_value(e)
    def mousePressEvent(self, e):
        self._calculate_clicked_value(e)
class PowerBar(QtWidgets.QWidget):
    colorChanged = QtCore.pyqtSignal()
    def __init__(self, steps=5, *args, **kwargs):
        super().__init__(*args, **kwargs)
        layout = QtWidgets.QVBoxLayout()
        layout.setContentsMargins(-10,-10,-10,-10)
        self._bar = _Bar(steps)
        layout.addWidget(self._bar)
        self._dial = QtWidgets.QDial()
        self._dial.setRange(-10,100)
        self._dial.setNotchesVisible(True)
        self._dial.setWrapping(False)
        self._dial.valueChanged.connect(self._bar._trigger_refresh)
        self._bar.clickedValue.connect(self._dial.setValue)
        layout.addWidget(self._dial)
        self.setLayout(layout)
    def __getattr__(self, name):
        if name in self.__dict__:
            return self[name]
        return getattr(self._dial, name)
    def setColor(self, color):
        self._bar.steps = [color] * self._bar.n_steps
        self._bar.update()
    def setColors(self, colors):
        self._bar.n_steps = len(colors)
        self._bar.steps = colors
        self._bar.update()
    def setBarPadding(self, i):
        self._bar._padding = int(i)
        self._bar.update()
    def setBarSolidPercent(self, f):
        self._bar._bar_solid_percent = float(f)
        self._bar.update()
    def setBackgroundColor(self, color):
        self._bar._background_color = QtGui.QColor(color)
        self._bar.update()
class Andro(QWidget):
   def __init__ (self):
      super().__init__()
      self.setMinimumSize(QSize(400,700))
      self.lay=QVBoxLayout ()
      self.media=QMediaPlayer()
      self.scene=QGraphicsScene(0,0,300,20)
      self.engine=p3.init("sapi5")
      self.voices=self.engine.getProperty("voices")
      self.engine.setProperty("voice",self.voices[1].id)
      self.ellipse=self.scene.addEllipse(0,0,170,170)
      self.elipse=self.scene.addEllipse(0,0,220,220)
      self.elipse.setPos(45,-110)
      self.ellipse.setPos(55,-70)
      self.pen=QPen(Qt.black)
      self.pencil=QPen(Qt.black)
      self.pencil.setWidth(4)
      self.pen.setWidth(5)
      self.ellipse.setPen(self.pen)
      self.elipse.setPen(self.pencil)
      self.brus=QBrush(Qt.blue)
      self.Brush=QBrush(Qt.black)
      self.elipse.setBrush(self.brus)
      self.ellipse.setBrush(self.Brush)
      self.elipse.setZValue(-40)
      self.view=QGraphicsView(self.scene)
      Apps=Sideapps()
      self.thepix=r"C:\Users\Bemnet\Documents\Documents\Pydroid3\B-rob\Images\B.jpg"
      self.Frame=QWidget()
      self.layv=QVBoxLayout()
      self.layt=QHBoxLayout()
      self.pix=QLabel()
      self.pix.setPixmap(QPixmap(r"C:\Users\Bemnet\Documents\Documents\Pydroid3\B-rob\Images\Background.jpg"))
      self.menu_btn=QPushButton(QIcon(r"C:\Users\Bemnet\Documents\Documents\Pydroid3\B-rob\Images\drawer.png"),"")
      self.menu_btn.setMaximumHeight(70)
      self.Frame.setMaximumHeight(70)
      self.layt.addWidget(self.menu_btn)
      self.layt.addWidget(self.pix)
      self.layv.addLayout(self.layt)
      self.Frame.setLayout(self.layv)
      self.lay.addWidget(self.Frame)
      self.mfnt=QFont()
      self.mfnt.setPointSize(20)
      self.mfnt.setBold(True)
      self.MENU=QWidget()
      self.bar=PowerBar(10)
      self.MENU.resize(200,800)
      self.menlab=QLabel(self.MENU)
      self.MENU.move(-500,0)
      self.menulab=QLabel()
      self.menulab.setText("Andro")
      self.menulab.setFont(self.mfnt)
      self.menulab.setPalette(QPalette(Qt.GlobalColor(16)))
      self.menulab.move(int(self.Frame.x()+self.Frame.width()/3.8),int(self.Frame.y()+self.Frame.height()/2.8))
      #if self.isFullScreen():
      #self.menulab.moveEvent(QMoveEvent(QPoint(int(self.Frame.x()+self.Frame.width()/2.6),int(self.Frame.y()+self.Frame.height()/2.4)),QPoint(int(self.Frame.x()+self.Frame.width()/2),int(self.Frame.y()+self.Frame.height()/1))))
      self.menulab.setMaximumSize(90,50)
      self.menlab.setGeometry(-70,-50,750,200)
      #self.menlab.setPixmap(QPixmap(r"C:\Users\Bemnet\Documents\Documents\Pydroid3\B-rob\Images\Backgroundm.jpg"))
      self.menu=QMenu()
      self.menu.move(0,300)
      self.menu.setMinimumSize(200,700)
      self.menu.setFont(self.mfnt)
      system=self.menu.addMenu(QIcon(r"C:\Users\Bemnet\Documents\Documents\Pydroid3\B-rob\Images\drawer.png"),"&File")
      self.menu.addSeparator()
      edit=self.menu.addMenu(QIcon(r"C:\Users\Bemnet\Documents\Documents\Pydroid3\B-rob\Imagesarrows.png"),"&Edit")
      self.menu.addSeparator()
      hellp=self.menu.addMenu("&Help")
      self.menu.addSeparator()
      sideapps=self.menu.addAction("SideApps")
      def activate(a):
          comma=a.text()
          if comma=="SideApps":
              Apps.show()
      self.menu.triggered.connect(activate)
      edit.addAction("Font")
      edit.addSeparator()
      edit.addAction("Volume")
      edit.addSeparator()
      theme=edit.addMenu("&Theme")
      theme.addAction("Normal")
      theme.addSeparator()
      theme.addAction("Dark")
      theme.addSeparator()
      theme.addAction("Light")
      theme.addSeparator()
      theme.addAction("Default")
      theme.addSeparator()
      theme.addAction("Snow")
      edit.addSeparator()
      sound=edit.addMenu("&Sound")
      sound.addAction("Male")
      sound.addSeparator()
      sound.addAction("Female")
      edit.addSeparator()
      input_=edit.addMenu("&Input type")
      input_.addAction("Voice recognition")
      input_.addSeparator()
      input_.addAction("Key board")
      system.addAction(QIcon(r"C:\Users\Bemnet\Documents\Documents\Pydroid3\B-rob\Images\open.png"),"Open")
      system.addSeparator()
      save=system.addAction(QIcon(r"C:\Users\Bemnet\Documents\Documents\Pydroid3\B-rob\Images\save.png"),"Save")
      system.addSeparator()
      copy=system.addAction(QIcon(r"C:\Users\Bemnet\Documents\Documents\Pydroid3\B-rob\Image\scopy.png"),"Copy")
      system.addSeparator()
      cut=system.addAction(QIcon(r"C:\Users\Bemnet\Documents\Documents\Pydroid3\B-rob\Images\back.png"),"Clear")
      system.addSeparator()
      system.addAction(QIcon(r"C:\Users\Bemnet\Documents\Documents\Pydroid3\B-rob\Images\arrow.png"),"Exit")
      hellp.addAction("About")
      hellp.addSeparator()
      hellp.addAction("Guide")
      hellp.addSeparator()
      hellp.addAction("Developer")
      oppen=QFileDialog()
      def vanish():
         self.MENU.hide()
      self.menu.aboutToHide.connect(vanish)
      self.mentxt=QLabel("<b>Andro<b>")
      menfnt=QFont()
      menfnt.setPointSize(50)
      menfnt.setBold(True )
      self.mentxt.setFont(menfnt)
      self.mentxt.setParent(self.MENU)
      self.mentxt.setGeometry(75,-15,400,30)
      anim = QPropertyAnimation(self.MENU, b"pos")
      anim.setStartValue(QPoint(-500,0))
      anim.setEasingCurve(QEasingCurve.OutCubic)
      anim.setEndValue(QPoint(0, 0))
      anim.setDuration(200)
      def showMenu():
         self.MENU.show()
         self.menu.show()
         anim.start()
      self.menu_btn.clicked.connect(showMenu)
      inputLayout=QHBoxLayout()
      line=QLineEdit()
      text=QTextEdit()
      self.view.setStyleSheet("""background-image: url(C:/Users/Bemnet/Documents/Documents/Pydroid3/B-rob/Images/Bg.jpg);
      border-radius:300px;
      padding:20px;""")
      textfnt=QFont()
      textfnt.setItalic(True )
      textfnt.setBold(True)
      textfnt.setPointSize(30)
      text.setFont(textfnt)
      copy.setEnabled(False )
      save.setEnabled(False )
      cut.setEnabled(False )
      def enable():
         copy.setEnabled(True)
         cut.setEnabled(True )
         save.setEnabled(True )
      text.textChanged.connect(enable)
      self.lay.addWidget(self.view)
      self.lay.addWidget(text)
      self.media.setVolume(50)
      def  say(arg):
            url=QUrl.fromLocalFile("C:\\Users\\Bemnet\\Documents\\Documents\\Pydroid3\\B-rob\\musics\\"+arg)
            self.content=QMediaContent(url)
            self.media.setMedia(self.content)
            self.media.play()
            engineBusy=True
            self.media.error.connect(playsound("C:\\Users\\Bemnet\\Documents\\Documents\\Pydroid3\\B-rob\\musics\\"+arg))
    #   @pyqtSlot()
    #   def f(state):
    #       if state==self.media.State.PlayingState:
    #         self.elipse.setScale([1,1.2,1.5,1.11,1.3,1.4,1.6,1.25,1.33,1.011,1.415][randint(0,10)])
    #   self.media.stateChanged.connect(f)
      self.hotword=""
      engineBusy=False
      rec=QAudioRecorder()
      welcomes=os.listdir("C:\\Users\\Bemnet\\Documents\\Documents\\Pydroid3\\B-rob\\wel")
      def speak(statement):
        # try:
        #     os.chdir(r"C:\Users\Bemnet\Documents\Documents\Pydroid3")
        #     talk=gTTS(text=statement,lang="en").save("andro.mp3")
        #     say("andro.mp3")
        self.engine.say(statement)
        self.engine.runAndWait()
        engineBusy=True
      def record(fname):
            rec.setAudioInput("voice_recogination")
            rec.setContainerFormat(rec.containerFormat())
            recsetting=QAudioEncoderSettings()
            recsetting.setQuality(QMultimedia.HighQuality)
            recsetting.setEncodingMode(QMultimedia.ConstantBitRateEncoding)
            rec.setEncodingSettings(recsetting)
            CURRENT_DIR = os.path.dirname(os.path.realpath(__file__))
            filename = os.path.join(CURRENT_DIR, fname)
            rec.setOutputLocation(QtCore.QUrl.fromLocalFile(filename))
            rec.record()
      def takeCommand():
                if self.hotword=="":
                    turl=QUrl.fromLocalFile("C:\\Users\\Bemnet\\Documents\\Documents\\Pydroid3\\B-rob\\wel\\"+welcomes[randint(0,len(welcomes)-3)])
                if self.hotword=="andr":
                    turl=QUrl.fromLocalFile("C:\\Users\\Bemnet\\Documents\\Documents\\Pydroid3\\B-rob\\wel\\"+welcomes[randint(3,len(welcomes)-1)])
                    self.content=QMediaContent(turl)
                    self.media.setMedia(self.content)
                    self.media.play()
                os.chdir(r"C:\Users\Bemnet\Documents\Documents\Pydroid3\B-rob")
                r = sR.Recognizer()
                with sR.Microphone(sample_rate=10000) as source:
                    r.pause_threshold=1
                    audio=r.listen(source)
                try:
                    query=r.recognize_google(audio, language='en-US')
                except:
                    query = r.recognize_vosk(audio, language='en-US')
                phrase=query.replace("{\n  ","").replace('"text" : "',"").replace('"\n}',"")
                print(f"User said: {phrase}\n")
                line.setText(phrase)
                if phrase=="":
                    self.hotword="andr"
                elif findall("^play song",phrase)or findall("^music ",phrase)or findall("^play",phrase):
                    self.hotword="andr"
                else:
                    self.hotword=""
                command.click()

    #   def stoprec():
    #     if False:
    #         rec.stop()
    #         try:
    #             transcript = openai.Audio.transcribe("whisper-1", open(r"C:\Users\Bemnet\Documents\Documents\Pydroid3\Stylesheet1.qss\Andro.mp4","rb"))
    #             line.setText(transcript["text"])
    #             command.click()
    #         except:
    #             say("B.mp4")
    #     else:
    #         line.setText(str(record()))
    #         command.click()
      def sy(a):
          try:
            ais=a.text()
          except:
            ais=a
          print(ais)
          if ais=="Exit":
              sys.exit()
          elif ais=="Copy": 
              text.selectAll()
              text.copy()
          elif ais=="Clear":
              text.clear()
          elif ais=="Save":
              save=QFileDialog()
              save.setAcceptMode(QFileDialog.AcceptSave)
              save.exec()
              saved=save.selectedFiles()[0]
              if saved!="":
                  name=open(saved,"w").write(str(text.toHtml()))
          elif ais=="Open":
                oppen.setFileMode(QFileDialog.AnyFile)
                oppen.setAcceptMode(QFileDialog.AcceptOpen)
                oppen.setDirectory(r"C:\Users\Bemnet\Documents\Documents\Pydroid3")
                oppen.exec()
                if oppen.fileSelected:
                    try:
                        Op=oppen.selectedFiles()[0]
                        if len(Op)>44:
                            txt=open(Op,"r")
                            rd=txt.read()
                            text.setText(rd)
                    except Exception as e:
                        speak("There was an error!")
                        print(e)
                        line.setText(e)
      def ed(a):
          bis=a.text()
          if bis=="Normal":
              app.setStyleSheet(sheet)
              text.setTextBackgroundColor(Qt.white)
              text.setTextColor(Qt.black )
              self.menu_btn.setStyleSheet("""border-color:beige;background:gold;""")
          if bis=="Dark":
              app.setStyleSheet(sheet.replace("beige","#191970").replace("Back2","Back4"))
              self.view.setStyleSheet("""border-color:blue;
              border-radius:300px;
              background-image: url(C:/Users/Bemnet/Documents/Documents/Pydroid3/B-rob/Images/Bg.jpg);""")
              text.setStyleSheet("""border-color:#000033;""")
              self.menu_btn.setStyleSheet("""border-color:red;background:purple;""")
              self.menu.setPalette(QPalette(Qt.GlobalColor(16)))
              text.setTextBackgroundColor(Qt.black)
              text.setTextColor(Qt.white )
          elif bis=="Default":
              app.setStyleSheet(sheet.replace("beige","#778899"). replace("Back2","Back"))
              text.setTextBackgroundColor(Qt.GlobalColor(13))
              text.setTextColor(Qt.blue)
              self.view.setStyleSheet("""border-color:wheat;
              border-radius:300px;
              background-image: url(C:/Users/Bemnet/Documents/Documents/Pydroid3/B-rob/Images/Bg.jpg);""")
              text.setStyleSheet("""border-color:gold;""")
          elif bis=="Light":
              app.setStyleSheet(sheet.replace("beige","white"). replace("Back2","").replace("wheat","snow"))
              text.setTextBackgroundColor(Qt.white)
              text.setTextColor(Qt.black)       
          elif bis=="Snow":
              app.setStyleSheet(sheet.replace("beige","#FFFAFA").replace("Back2",""))
              text.setTextBackgroundColor(Qt.gray)
              text.setTextColor(Qt.white )
          elif bis=="Female":
              self.engine.setProperty("voice",self.voices[1].id)
              speak("Proceed,if you like this voice.")
          elif bis=="Male":
              self.engine.setProperty("voice",self.voices[0].id)
              speak("Proceed,if you like this voice.")
          elif bis=="Volume":
              def vol(i):
                 self.media.setVolume(i)
              self.bar._dial.sliderMoved.connect (vol)
              self.bar._dial.setValue(self.media.volume())
              self.bar.setGeometry(self.width()-60,140,50,180)
              self.bar.setParent(self)
              self.bar.show()
          elif bis =="Font":
              thef=QFontDialog()
              thef.setCurrentFont(textfnt)
              fnt=thef.getFont()
              if fnt[1]:
                  text.setFont(fnt[0])
          elif bis=="Key board":
             if not line.isVisible()and not command.isVisible():
                 command.show()
                 line.show()
             self.Frame.setFixedHeight(100)
             self.layv.addLayout(inputLayout)
          elif bis=="Voice recognition":
             if line.isVisible()and command.isVisible():
                self.Frame.setFixedHeight(65)
                command.hide()
                line.hide()
                say("WELCOME.mp3")
      def hp(a):
          his=a.text()
          if his=="About":
              about=QMessageBox.information(self, "About B-rob(Andro)","This is an AI app which is an open source & which is built by the great computer Scientist <b>Bemnet</b> to connect people with the new generative AI , <b>B-rob(Andro)</b>.",QMessageBox.NoButton)
          elif his=="Guide":
              guide=QDialog(self)
              guide.setFixedSize(QSize(1000,600))
              guide.setPalette(QPalette(Qt.GlobalColor(16)))
              sort=QHBoxLayout()
              guide.setWindowTitle("Guide")
              labe=QLabel()
              label1=QLabel()
              label1font=QFont()
              label1font.setPointSize(8)
              label1font.setBold(True)
              label1.setFont(label1font)
              labe.setPixmap(QPixmap(r"C:\Users\Bemnet\Documents\Documents\Pydroid3\B-rob\Images\Guide.jpg"))
              label1.setText("""As shown in the picture above the menu bar at 
      the top of the app has three menus:
     +1 [MENU]:
            - [FILE] : It's for managing  the text 
             area by copying, saving, 
             opening, cutting and for exiting the app safely. 
             -[EDIT] : It's for playing around with the 
              ai volume ,the app's theme & for managing 
              the text area font,for choosing 
             how you want to interact to the
             ai either by typing or by voice,for 
             changing the font of the ai response.
             -[HELP] : It's for getting help about the 
             use,about the app & the developer.
             
      +2[B Icon] : It's the icon of the APP.
             
      +3[TEXT Area] : It's used to interact
             with the ai with reading and getting It's
             responses by text.
       +4[Widget] : 
       +5[Andro] : The name of the Ai.""")
              btn=QDialogButtonBox (QDialogButtonBox.Ok)
              def accept ():
                  guide.close()
              btn.accepted.connect(accept)
              sort.addWidget(labe)
              sort.addWidget(label1)
              sort.addWidget(btn)
              guide.setLayout(sort)
              guide.exec()
          else:
              dev=QMessageBox.information(self,"Developer","The Great <b>Bemnet Suleman</b>",QMessageBox.NoButton)
      os.chdir(r"C:\Users\Bemnet\Documents\Documents\Pydroid3\B-rob")
      command=QPushButton("Pass")
      command.setMinimumSize(50,30)
      line.setMinimumSize(320,30)
      inputLayout.addWidget(line)
      inputLayout.addWidget(command)
      def take_cmd():
         nos=enumerate("zero,one,two,three,four,five,six,seven,eight,nine".split(","))
         cm=str(line.text())
         for i in nos:
             if i[1] in cm:
                 cm=cm.replace(i[1],str(i[0]))
         print (cm)
         cmd=cm.lower()
         if findall("^hi",cmd) or findall("^hey",cmd) or findall("^what's up",cmd)or findall("^andrew",cmd):
            if "hi"in cmd:
               text.setText("Hi Bemnet!👋")
            elif "hey"in cmd:
               text.setText("Hey Bemnet!👐")
            elif "what's up" in cmd:
               text.setText("what's up Bemnet!🤘")
            else:
               text.setText("Did you call me Bemnet?🤔")
               sleep(2)
               takeCommand()
            line.clear()
            speak(str(text.toPlainText()))
         elif findall ("how are you",cmd)or findall("how are you doing",cmd):
            if "doing" in cmd:
               text.setText("I am fine .\nI'm here for help.🙂")
            else:
               text.setText("I am doing well as expected. 😄")
            line.clear()
            speak(str(text.toPlainText()))
         elif findall("^what is your name",cmd):
            text.setText("My name is Andro 🌌")
            line.clear()
            speak(str(text.toPlainText()))
         elif findall("date",cmd):
            text.setText(datetime.strftime(datetime.now(),"%A %h %d %Y"))
            line.clear()
            speak(str(text.toPlainText()))
         elif findall("time",cmd):
            text.setText(datetime.strftime(datetime.now(),"%I:%M:%S,%p"))
            line.clear()
            speak(str(text.toPlainText()).replace(":",""))
         elif findall("^tell me",cmd):
            cmd.replace("tell me","")
            line.clear()
            speak(str(text.toPlainText()))
         elif findall("thanks",cmd)or findall("thank you", cmd):
            line.clear()
            text.setText("Your welcome!")
            speak(str(text.toPlainText()))
         elif findall("bluetooth",cmd):
            line.clear()
            speak(str(text.toPlainText()))
         elif findall("record",cmd):
            cmd=cmd.replace("record ","")
            speak("Recording...")
            record(cmd)
            line.clear ()
         elif findall("shut down",cmd)or findall ("bye",cmd):
            speak("Bye! see you later!")
            sys.exit()
            line.clear()
         elif findall ("clear",cmd):
            sy(a="Clear")
            line.clear()
            speak("Sure!")
         elif findall ("^copy",cmd):
            sy(a="Copy")
            line.clear()
            speak("Sure!")
         elif findall ("^save",cmd):
            sy(a="Save")
            line.clear()
            speak("Sure!")
         elif findall ("^open",cm):
            speak("Sure!")
            oppen.selectFile(cm[5:])
            sy(a="Open")
            line.clear()
         elif findall ("exit",cmd):
            sy(a="Exit")
            line.clear()
            speak("Sure!")
         elif findall("capture",cmd)or findall ("camera",cmd):
            line.clear()
            speak(str(text.toPlainText()))
         elif findall("^play song",cm)or findall("^music ",cm)or findall("^play",cm)or findall("^list songs",cm)or findall("^playlist",cm):
            pline=cm
            pline=pline.replace("play song ","")
            pline=pline.replace ("play ","")
            pline=pline.replace("music ","")
            pline=pline.replace("minus ","-").replace("too","2").replace("for","4").replace(" ","")
            musics=os.listdir(r"C:\Users\Bemnet\Documents\Documents\Pydroid3\B-rob\musics")
            musics=list(filter(lambda x:".mp3" in x or ".m4a" in x or ".mxx" in x,musics))
            if "playlist" in cmd or "listsongs" in cmd:
                text.setText(str(musics))
            else:
                try:
                    text.setText("Playing,"+musics[int(pline)]+"...")
                    speak(str(text.toPlainText()))
                    say(musics[int(pline)])
                    line.clear()
                except:
                    text.setText("unknown index,there is no song with that index.")
                    speak(text.toPlainText())
         elif findall("^pause",cmd):
             self.media.pause()
             rec.pause()
         elif findall("^stop",cmd):
             self.media.stop()
             self.engine.stop()
             rec.stop()
         elif findall("book",cmd):
            cmd=cmd.replace("book ","")
            text.setText (cmd)
            note=text.toPlainText()
            with open("note.txt","w") as memo:
               memo.write(note)
            line.clear ()
            speak("Okay!Sure")
         elif findall("^read",cmd):
             speak(str(text.toPlainText()))
         elif findall ("^help me",cmd)or findall("^i need help",cmd):
            text.setText("OH! What happened? How can I help you?")
            line.clear()
            speak(str(text.toPlainText()))
         elif findall("my location",cmd):
            line.clear()
            speak(str(text.toPlainText()))
         elif findall("^opendd", cmd)or findall("go to",cmd):
            line.clear()
            speak(str(text.toPlainText()))
         elif findall("who made you",cmd):
            text.setText("The person who made me is the Great Bemnet")
            speak(str(text.toPlainText()))
            line.clear()
            speak(str(text.toPlainText()))
         elif findall("commands",cmd):
            line.clear()
            speak(str(text.toPlainText()))
         elif findall ("^fine",cmd):
            text.setText("Thank you!")
            line.clear()
            speak(str(text.toPlainText()))
         elif findall("^question",cmd):
            cmd=cmd.replace("question ","")
            try:
               """promp=openai.Completion.create(engine="gpt-3.5-turbo",prompt=cmd,max_tokens=2000)
               text.setText(promp["choices"][0]["text"])"""
               text.setText(wiki.summary(cmd))
               speak(str(text.toPlainText()))
               line.clear()
            except Exception as e:
               print(e)
               text.setText("""No internet connection!
please try again later""")
               speak(str(text.toPlainText()))
         else:
            confuseds=os.listdir("C:\\Users\\Bemnet\\Documents\\Documents\\Pydroid3\\B-rob\\confused\\")
            url=QUrl.fromLocalFile("C:\\Users\\Bemnet\\Documents\\Documents\\Pydroid3\\B-rob\\confused\\"+confuseds[randint(0,len(confuseds)-1)])
            self.content=QMediaContent(url)
            self.media.setMedia(self.content)
            self.media.play()
      recognizer=sR.Recognizer()
      recognizer.listen_in_background(sR.Microphone(sample_rate=10000),lambda z,x:takeCommand() if self.hotword in recognizer.recognize_vosk(x,language='en-US') and not engineBusy else None,1)
      if line.keyPressEvent(QKeyEvent(QEvent.registerEventType(1),2,Qt.KeyboardModifier("1"))):
             command.click()
      command.clicked.connect(take_cmd)
      system.triggered.connect(sy)
      edit.triggered.connect(ed)
      hellp.triggered.connect(hp)
      self.setLayout(self.lay)
      self.menulab.setParent(self)
      self.menlab.setPixmap(QPixmap(r"C:\Users\Bemnet\Documents\Documents\Pydroid3\B-rob\Images\Chat.jpg"))
      self.button = QPushButton()
      self.button.clicked.connect(takeCommand)
      self.MENU.setParent(self)
      self.menu.setParent(self.MENU)
      self.button.setStyleSheet("""width:90px;  
      height:100px;
      padding-left: 0px;
    padding-top:0px;
     border-width: 0px;
    border-radius:0px;""")
      self.mic=self.scene.addWidget(self.button)
      self.mic.setPos(90,-20)
      pixmap=self.scene.addPixmap(QPixmap(self.thepix))
      pixmap.setPos(90,-20)
      pixmap.setScale(0.6)
   def resizeEvent(self,event):
       self.bar.move(event.size().width()-60,140)
   def mouseMoveEvent(self,event):
      self.button.move(event.x()-100,event.y()-100)
   def mousePressEvent (self, event):
       self.bar.hide()
       self.MENU.hide()
class Sideapps(QTabWidget):
    def __init__(self):
            super().__init__()
            ted=QTextEdit()
            ted.setTextColor(QColor(1000))
            fnt=QFont()
            fnt.setBold(True)
            fnt.setPointSize(20)
            ted.setFont(fnt)
            ted.setPlaceholderText("Hello&Welcome!")
            uyj=QPushButton ("exit")
            dfg=QPushButton ("Save")
            jkt=[Qt.red,Qt.blue,Qt.green,Qt.yellow,Qt.black,Qt.white,Qt.gray]
            eft=QWidget ()
            djd=QGridLayout()
            e=QPushButton ()
            wyhg=QPushButton ("change")
            def can ():
                mas=QDialog(eft)
                lader=QVBoxLayout ()
                mas.setLayout(lader)
                mas.setWindowTitle("Question!")
                lablin=QLabel("Do you want html or plain text file?")
                lablin.setFont(fnt)
                lader.addWidget(lablin)
                radi=QRadioButton("html")
                chooser=QLineEdit()
                chooser.setDisabled(True)
                def html():
                    global ss
                    ss=ted.toHtml()
                    chooser.setEnabled(True)
                radi.clicked.connect(html)
                redi=QRadioButton ("plain text")
                def plain():
                    global ss
                    ss=ted.toPlainText()
                    chooser.setEnabled(True)
                redi.clicked.connect(plain)
                chooser.setPlaceholderText("Select name")
                def finished ():
                    if ss==ted.toPlainText():
                        global filename
                        filename=str(chooser.text())+".txt"
                    else:
                        filename=str(chooser.text())+".html"
                    return filename
                chooser.editingFinished.connect(finished)
                lader.addWidget(radi)
                lader.addWidget(redi)
                lader.addWidget(chooser)
                mas.setWindowIcon(QIcon("/storage/emulated/0/xy.jpg"))
                btn=QDialogButtonBox (QDialogButtonBox.Save|QDialogButtonBox.Cancel)
                lader.addWidget(btn)
                def accept():
                    if filename not in os.listdir():
                        file=open(filename,"w")
                        file.write(ss)
                    if file:
                        message=QMessageBox.information(eft,"Saved","Saved successfuly")
                    else:
                        warn=QMessageBox()
                        warn.setWindowTitle("Warning!")
                        warn.setText("File name"+filename+" already exists.")
                        warn.setIcon(QMessageBox.Warning)
                        warn.exec()
                btn.accepted.connect(accept)
                def reject ():
                    mas.close()
                btn.rejected.connect(reject)
                mas.show()
            def could ():
                s=QPalette (jkt[randint(0,6)])
                app.setPalette(s)
            def exit ():
                sys.exit()
            dfg. clicked.connect(can)
            wyhg.clicked.connect(could)
            uyj.clicked.connect(exit)
            djd.addWidget(ted)
            djd.addWidget(dfg)
            djd.addWidget(wyhg)
            djd.addWidget(uyj)
            eft.setLayout(djd)
            k=QPalette(QPalette(Qt.white))
            hy=QWidget()
            c=QVBoxLayout ()
            z=QHBoxLayout()
            hy.setLayout(c)
            b=QSlider()
            b.setTickPosition(QSlider.TicksBothSides)
            o=QDial()
            g=QComboBox()
            f=QRadioButton("Radio")
            def hop(i):
                o.setGeometry(150,200,200,i*2)
                f.resize(i*2,i*2)
            def ho(i):
                s=QPalette(jkt[i])
                hy.setPalette(s)
                e.setPalette(s)
            o.setRange(0,5)
            o.setSingleStep(1)
            o.sliderMoved.connect(ho)
            b.setRange(20,500)
            b.setSingleStep(1)
            b.sliderMoved.connect(hop)
            e.animateClick(100)
            e.setText("Hello")
            e.setStatusTip("hello")
            e.setToolTip("Hello")
            e.setPalette(k)
            e.setGeometry(400,300,200,200)
            g.addItems(["Banana","Orange","Pineaple","apple"])
            g.setEditable(True)
            scroll=QScrollArea()
            c.addWidget(b)
            c.addWidget (f)
            c.addWidget(o)
            c.addWidget (g)
            c.addWidget(e)
            app.setPalette(k)
            class Window(QWidget):
                def __init__(self):
                    super().__init__()
            
                    self.setWindowTitle("PyQt5 Media Player")
                    self.setGeometry(350, 100, 700, 500)
                    self.setWindowIcon(QIcon('player.png'))
            
                    p =self.palette()
                    p.setColor(QPalette.Window, Qt.black)
                    self.setPalette(p)
            
                    self.init_ui()
            
            
                    self.show()
            
            
                def init_ui(self):
            
                    #create media player object
                    self.mediaPlayer = QMediaPlayer(None, QMediaPlayer.VideoSurface)
            
            
                    #create videowidget object
            
                    videowidget = QVideoWidget()
            
            
                    #create open button
                    openBtn = QPushButton('Open Video')
                    openBtn.setFixedSize(200,100)
                    openBtn.clicked.connect(self.open_file)
            
            
            
                    #create button for playing
                    self.playBtn = QPushButton()
                    self.playBtn.setEnabled(False)
                    self.playBtn.setFixedSize(50,50)
                    self.playBtn.setIcon(self.style().standardIcon(QStyle.SP_MediaPlay))
                    self.playBtn.clicked.connect(self.play_video)
            
            
            
                    #create slider
                    self.slider = QSlider(Qt.Horizontal)
                    self.slider.setRange(0,0)
                    self.slider.sliderMoved.connect(self.set_position)
            
            
            
                    #create label
                    self.label = QLabel()
                    self.label.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Maximum)
            
            
                    #create hbox layout
                    hboxLayout = QHBoxLayout()
                    hboxLayout.setContentsMargins(0,0,0,0)
            
                    #set widgets to the hbox layout
                    hboxLayout.addWidget(openBtn)
                    hboxLayout.addWidget(self.playBtn)
                    hboxLayout.addWidget(self.slider)
            
            
            
                    #create vbox layout
                    vboxLayout = QVBoxLayout()
                    vboxLayout.addWidget(videowidget)
                    vboxLayout.addLayout(hboxLayout)
                    vboxLayout.addWidget(self.label)
            
            
                    self.setLayout(vboxLayout)
            
                    self.mediaPlayer.setVideoOutput(videowidget)
            
            
                    #media player signals
            
                    self.mediaPlayer.stateChanged.connect(self.mediastate_changed)
                    self.mediaPlayer.positionChanged.connect(self.position_changed)
                    self.mediaPlayer.durationChanged.connect(self.duration_changed)
            
            
                def open_file(self):
                    filename, _ = QFileDialog.getOpenFileName(self, "Open Video")
            
                    if filename != '':
                        self.mediaPlayer.setMedia(QMediaContent(QUrl.fromLocalFile(filename)))
                        self.playBtn.setEnabled(True)
            
            
                def play_video(self):
                    if self.mediaPlayer.state() == QMediaPlayer.PlayingState:
                        self.mediaPlayer.pause()
            
                    else:
                        self.mediaPlayer.play()
            
            
                def mediastate_changed(self, state):
                    if self.mediaPlayer.state() == QMediaPlayer.PlayingState:
                        self.playBtn.setIcon(
                            self.style().standardIcon(QStyle.SP_MediaPause)
            
                        )
            
                    else:
                        self.playBtn.setIcon(
                            self.style().standardIcon(QStyle.SP_MediaPlay)
            
                        )
            
                def position_changed(self, position):
                    self.slider.setValue(position)
            
            
                def duration_changed(self, duration):
                    self.slider.setRange(0, duration)
            
            
                def set_position(self, position):
                    self.mediaPlayer.setPosition(position)
            
            
                def handle_errors(self):
                    self.playBtn.setEnabled(False)
                    self.label.setText("Error: " + self.mediaPlayer.errorString())
            
            
            

            
            window=Window()
            window.setPalette(QPalette(Qt.black))
            lay=QVBoxLayout()
            label=QLabel("Hello")
            wid=QWidget()
            font=label.font()
            font.setPointSize(20)
            label.setAlignment(Qt.AlignCenter)
            label.setText("Hello")
            label.setFont(font)
            box=QComboBox()
            box.addItems(["like","follow","subscribe","moveon","turn on","notify","record","review","comment","React","others","..."])
            mes=QMessageBox()
            nes=QMessageBox ()
            nes.setStandardButtons(QMessageBox.Ok|QMessageBox.Cancel)
            nes.setDefaultButton(QMessageBox.Ok)
            text=QLineEdit()
            line=QLineEdit ()
            line.setEchoMode(QLineEdit.Password)
            bcxd=line.setReadOnly(True)
            def no():
                    d=QMessageBox()
                    d.setWindowTitle ("NO YOU CAN'T!")
                    d.setText("Type your account name first. ")
                    d.setStandardButtons(QMessageBox.Ok| QMessageBox.Cancel)
                    d.setDefaultButton(QMessageBox.Ok)
                    d.setIcon(QMessageBox.Information)
                    asd=d.exec()
                    if asd==QMessageBox.Cancel:
                        sys.exit()
                    d.exec()
            button =QPushButton ("Check identity")
            spin=QSlider(Qt.Horizontal)
            def move(i):
                font=label.font()
                font.setPointSize(i*1)
                label.setFont(font)
            def rewidth(i):
                wid.setFixedWidth(10*i)
            spoon=QSlider (Qt.Vertical)
            spoon.setFixedSize(100,600)
            spin.setFixedSize(400,100)
            dial=QDial(wid)
            dial.setFixedSize(200,200)
            dial.setRange(5,200)
            dial.setSingleStep(1)
            dial.sliderMoved.connect (move)
            spoon.setRange(20,200)
            spoon.setSingleStep(10)
            spin.setRange(50,200)
            spin.setSingleStep(1)
            def resize(i):
                wid.setFixedHeight(10*i)
            spin.sliderMoved.connect(resize)
            spoon.sliderMoved.connect(rewidth)
            def tex():
                if str(text.text())=="Bemnet Suleman":
                    mes.setWindowTitle("Correct")
                    mes.setText("Now By press the button ok you can proceed and type your password.")
                    mes.setStandardButtons(QMessageBox.Cancel|QMessageBox.Ok)
                    mes.exec()
                    line.setReadOnly(False)
                else:
                    mes.setWindowTitle ("You are not allowed!")
                    mes.setText("Try  again and type your name correctly")
                    mes.setStandardButtons(QMessageBox.Cancel|QMessageBox.Ok)
                    mes.exec()
            def pas():
                if str(line.text())=="1q2w3e4r5t":
                    nes.setWindowTitle("Correct") 
                    nes.setText("Welcome to your account Bemnet suleman")
                    nes.exec()
                else:
                    ned=QMessageBox()
                    ned.setStandardButtons(QMessageBox.Ok|QMessageBox.Cancel)
                    ned.setDefaultButton(QMessageBox.Ok)
                    ned.setWindowTitle("Incorrect!")
                    ned.setText ("You have typed wrong password ")
                    ned.setInformativeText("Forgot your password?")
                    ned.exec()
            def change():
                return label.setText("You check the button")
            def notify():
                return label.setText("you edited the combo box")
            box.currentTextChanged.connect(notify)
            box.setEditable(True)
            bx=QCheckBox()
            bx.setCheckState(Qt.PartiallyChecked)
            bx.setText("Save this video ")
            abc=QListWidget()
            abc.addItems(["Box","SpinBox","Label","Widget","Dial","ComboBox","Switch","and so on","...","...."])
            line.setPlaceholderText("your password here ")
            line.setMaxLength(20)
            line.editingFinished.connect(pas)
            text.setPlaceholderText("your name here")
            text.editingFinished.connect(tex)
            text.setMaxLength(20)
            box.setMaxCount(20)
            bx.stateChanged.connect(change)
            lay.addWidget (spin)
            lay.addWidget (spoon)
            lay.addWidget (button )
            lay.addWidget (text)
            lay.addWidget(line)
            lay.addWidget (abc)
            lay.addWidget(bx)
            lay.addWidget(label)
            lay.addWidget(box)
            dial.move(QPoint(150,200))
            dial.setFixedSize(500,500)
            wid.setLayout(lay)

            self.addTab(eft,"Mine")
            self.addTab(hy,"Tab")
            self.insertTab(2,window,"BPlayer")
            self.addTab(wid,"widgets")
            t=QTabBar()
            t.addTab(QIcon("/storage/emulated/0/Download/B.jpg"),"BIDE")
            t.addTab(QIcon("/storage/emulated/0/Download/Bg.jpg"),"Budio")
            t.addTab(QIcon("/storage/emulated/0/Download/B1.jpg"),"BPlayer")
            t.addTab(QIcon("/storage/emulated/0/Download/Bg1.jpg"),"Widgets")
            t.setUsesScrollButtons(False)
            t.setDocumentMode(False)
            t.setMovable(True)
            t.setIconSize(QSize(250,50))
            t.setTabTextColor(0,Qt.red)
            t.setTabTextColor(2,Qt.red)
            t.setTabTextColor(1,Qt.red)
            self.setTabBar(t)
            self.setTabPosition(QTabWidget.North)
if __name__=="__main__":
   wis=Andro()
   wis.show()
   sys.exit(app.exec())




