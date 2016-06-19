# -*- coding: utf-8 -*-

# Form implementation generated from reading ui file 'event_edit_dialog.ui'
#
# Created by: PyQt4 UI code generator 4.11.4
#
# WARNING! All changes made in this file will be lost!

from PyQt4 import QtCore, QtGui

try:
    _fromUtf8 = QtCore.QString.fromUtf8
except AttributeError:
    def _fromUtf8(s):
        return s

try:
    _encoding = QtGui.QApplication.UnicodeUTF8
    def _translate(context, text, disambig):
        return QtGui.QApplication.translate(context, text, disambig, _encoding)
except AttributeError:
    def _translate(context, text, disambig):
        return QtGui.QApplication.translate(context, text, disambig)

class Ui_Dialog(object):
    def setupUi(self, Dialog):
        Dialog.setObjectName(_fromUtf8("Dialog"))
        Dialog.resize(400, 327)
        self.buttonBox = QtGui.QDialogButtonBox(Dialog)
        self.buttonBox.setGeometry(QtCore.QRect(290, 20, 81, 241))
        self.buttonBox.setOrientation(QtCore.Qt.Vertical)
        self.buttonBox.setStandardButtons(QtGui.QDialogButtonBox.Cancel|QtGui.QDialogButtonBox.Ok)
        self.buttonBox.setObjectName(_fromUtf8("buttonBox"))
        self.plainTextEdit = QtGui.QPlainTextEdit(Dialog)
        self.plainTextEdit.setGeometry(QtCore.QRect(20, 50, 251, 171))
        self.plainTextEdit.setObjectName(_fromUtf8("plainTextEdit"))
        self.plainTextEdit_2 = QtGui.QPlainTextEdit(Dialog)
        self.plainTextEdit_2.setGeometry(QtCore.QRect(20, 230, 251, 51))
        self.plainTextEdit_2.setStyleSheet(_fromUtf8("font: italic 9pt \"Sans Serif\";\n"
"background-color: rgb(239, 235, 231);"))
        self.plainTextEdit_2.setFrameShape(QtGui.QFrame.NoFrame)
        self.plainTextEdit_2.setFrameShadow(QtGui.QFrame.Plain)
        self.plainTextEdit_2.setLineWidth(0)
        self.plainTextEdit_2.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
        self.plainTextEdit_2.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
        self.plainTextEdit_2.setTextInteractionFlags(QtCore.Qt.TextSelectableByKeyboard|QtCore.Qt.TextSelectableByMouse)
        self.plainTextEdit_2.setBackgroundVisible(False)
        self.plainTextEdit_2.setObjectName(_fromUtf8("plainTextEdit_2"))
        self.errorlabel = QtGui.QLabel(Dialog)
        self.errorlabel.setGeometry(QtCore.QRect(30, 290, 341, 16))
        font = QtGui.QFont()
        font.setBold(True)
        font.setItalic(False)
        font.setWeight(75)
        self.errorlabel.setFont(font)
        self.errorlabel.setStyleSheet(_fromUtf8("color: rgb(255, 0, 0);"))
        self.errorlabel.setText(_fromUtf8(""))
        self.errorlabel.setObjectName(_fromUtf8("errorlabel"))
        self.events_title = QtGui.QLineEdit(Dialog)
        self.events_title.setGeometry(QtCore.QRect(60, 20, 211, 23))
        self.events_title.setObjectName(_fromUtf8("events_title"))
        self.label = QtGui.QLabel(Dialog)
        self.label.setGeometry(QtCore.QRect(20, 20, 41, 21))
        self.label.setObjectName(_fromUtf8("label"))

        self.retranslateUi(Dialog)
        QtCore.QObject.connect(self.buttonBox, QtCore.SIGNAL(_fromUtf8("accepted()")), Dialog.validate)
        QtCore.QObject.connect(self.buttonBox, QtCore.SIGNAL(_fromUtf8("rejected()")), Dialog.reject)
        QtCore.QMetaObject.connectSlotsByName(Dialog)

    def retranslateUi(self, Dialog):
        Dialog.setWindowTitle(_translate("Dialog", "Event definition", None))
        self.plainTextEdit_2.setPlainText(_translate("Dialog", "One event per line with format:\n"
"\"event string\", TTL, ID, timestamp\n"
"(the last three parameters are optional)", None))
        self.label.setText(_translate("Dialog", "Title", None))

