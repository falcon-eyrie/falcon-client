# -*- coding: utf-8 -*-

# Form implementation generated from reading ui file 'widget.ui'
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

class Ui_Container(object):
    def setupUi(self, Container):
        Container.setObjectName(_fromUtf8("Container"))
        Container.resize(278, 156)
        sizePolicy = QtGui.QSizePolicy(QtGui.QSizePolicy.Fixed, QtGui.QSizePolicy.Fixed)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(Container.sizePolicy().hasHeightForWidth())
        Container.setSizePolicy(sizePolicy)
        Container.setMinimumSize(QtCore.QSize(278, 156))
        font = QtGui.QFont()
        font.setBold(False)
        font.setWeight(50)
        Container.setFont(font)
        self.verticalLayout = QtGui.QVBoxLayout(Container)
        self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))
        self.groupBox = QtGui.QGroupBox(Container)
        self.groupBox.setCheckable(True)
        self.groupBox.setChecked(True)
        self.groupBox.setObjectName(_fromUtf8("groupBox"))
        self.button_back = QtGui.QPushButton(self.groupBox)
        self.button_back.setGeometry(QtCore.QRect(170, 30, 80, 16))
        self.button_back.setObjectName(_fromUtf8("button_back"))
        self.event_current = QtGui.QLabel(self.groupBox)
        self.event_current.setGeometry(QtCore.QRect(10, 50, 150, 24))
        font = QtGui.QFont()
        font.setPointSize(11)
        font.setBold(True)
        font.setWeight(75)
        self.event_current.setFont(font)
        self.event_current.setAlignment(QtCore.Qt.AlignCenter)
        self.event_current.setObjectName(_fromUtf8("event_current"))
        self.autowrap = QtGui.QCheckBox(self.groupBox)
        self.autowrap.setGeometry(QtCore.QRect(170, 108, 85, 20))
        font = QtGui.QFont()
        font.setItalic(True)
        self.autowrap.setFont(font)
        self.autowrap.setObjectName(_fromUtf8("autowrap"))
        self.button_submit = QtGui.QPushButton(self.groupBox)
        self.button_submit.setGeometry(QtCore.QRect(170, 50, 80, 24))
        font = QtGui.QFont()
        font.setPointSize(11)
        font.setBold(False)
        font.setWeight(50)
        self.button_submit.setFont(font)
        self.button_submit.setStyleSheet(_fromUtf8("color: rgb(170, 0, 0);"))
        self.button_submit.setObjectName(_fromUtf8("button_submit"))
        self.button_edit_events = QtGui.QPushButton(self.groupBox)
        self.button_edit_events.setGeometry(QtCore.QRect(10, 108, 81, 20))
        font = QtGui.QFont()
        font.setItalic(True)
        self.button_edit_events.setFont(font)
        self.button_edit_events.setDefault(False)
        self.button_edit_events.setFlat(False)
        self.button_edit_events.setObjectName(_fromUtf8("button_edit_events"))
        self.event_next = QtGui.QLabel(self.groupBox)
        self.event_next.setGeometry(QtCore.QRect(10, 78, 150, 16))
        self.event_next.setStyleSheet(_fromUtf8("color: rgb(0, 85, 127);"))
        self.event_next.setAlignment(QtCore.Qt.AlignCenter)
        self.event_next.setObjectName(_fromUtf8("event_next"))
        self.event_previous = QtGui.QLabel(self.groupBox)
        self.event_previous.setGeometry(QtCore.QRect(10, 30, 150, 16))
        self.event_previous.setStyleSheet(_fromUtf8("color: rgb(0, 85, 127);"))
        self.event_previous.setAlignment(QtCore.Qt.AlignCenter)
        self.event_previous.setObjectName(_fromUtf8("event_previous"))
        self.button_skip = QtGui.QPushButton(self.groupBox)
        self.button_skip.setGeometry(QtCore.QRect(170, 78, 80, 16))
        self.button_skip.setObjectName(_fromUtf8("button_skip"))
        self.button_restart = QtGui.QPushButton(self.groupBox)
        self.button_restart.setGeometry(QtCore.QRect(100, 108, 51, 20))
        font = QtGui.QFont()
        font.setItalic(True)
        self.button_restart.setFont(font)
        self.button_restart.setDefault(False)
        self.button_restart.setFlat(False)
        self.button_restart.setObjectName(_fromUtf8("button_restart"))
        self.verticalLayout.addWidget(self.groupBox)

        self.retranslateUi(Container)
        QtCore.QObject.connect(self.button_back, QtCore.SIGNAL(_fromUtf8("clicked()")), Container.event_back)
        QtCore.QObject.connect(self.button_skip, QtCore.SIGNAL(_fromUtf8("clicked()")), Container.event_skip)
        QtCore.QObject.connect(self.button_submit, QtCore.SIGNAL(_fromUtf8("clicked()")), Container.event_submit)
        QtCore.QObject.connect(self.button_edit_events, QtCore.SIGNAL(_fromUtf8("clicked()")), Container.edit_events)
        QtCore.QObject.connect(self.button_restart, QtCore.SIGNAL(_fromUtf8("clicked()")), Container.restart_sequence)
        QtCore.QObject.connect(self.autowrap, QtCore.SIGNAL(_fromUtf8("stateChanged(int)")), Container.autowrap_changed)
        QtCore.QMetaObject.connectSlotsByName(Container)

    def retranslateUi(self, Container):
        Container.setWindowTitle(_translate("Container", "Form", None))
        self.groupBox.setTitle(_translate("Container", "Name", None))
        self.button_back.setText(_translate("Container", "back", None))
        self.event_current.setText(_translate("Container", "current event", None))
        self.autowrap.setText(_translate("Container", "auto wrap", None))
        self.button_submit.setText(_translate("Container", "submit", None))
        self.button_edit_events.setText(_translate("Container", "edit events", None))
        self.event_next.setText(_translate("Container", "next event", None))
        self.event_previous.setText(_translate("Container", "previous event", None))
        self.button_skip.setText(_translate("Container", "skip", None))
        self.button_restart.setText(_translate("Container", "restart", None))

