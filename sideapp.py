from PyQt5.QtWidgets import*
from PyQt5.QtGui import *
from PyQt5.QtCore import *
import sys
import os
os.chdir(r"C:\Users\Bemnet\Documents\Documents\Pydroid3")
import random
a=QApplication (sys.argv)
a.setStyle("Linuxs")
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
	s=QPalette (jkt[random.randint(0,6)])
	a.setPalette(s)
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
tb=QTabWidget()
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
a.setPalette(k)
eft.setLayout(c)
from PyQt5.QtWidgets import QApplication, QWidget, QPushButton, QHBoxLayout, QVBoxLayout, QLabel, \
    QSlider, QStyle, QSizePolicy, QFileDialog
import sys
from PyQt5.QtMultimedia import QMediaPlayer, QMediaContent
from PyQt5.QtMultimediaWidgets import QVideoWidget
from PyQt5.QtGui import QIcon, QPalette
from PyQt5.QtCore import Qt, QUrl
 
 
 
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

s.addTab(eft,"Mine")
tb.addTab(hy,"Tab")
tb.insertTab(2,window,"BPlayer")
tb.addTab(wid,"widgets")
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
tb.setTabBar(t)
tb.setTabPosition(QTabWidget.North)
tb.show()
a.exec()