# -*- coding: utf-8 -*-

# Form implementation generated from reading ui file 'event_group.ui'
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
        Container.resize(278, 159)
        sizePolicy = QtGui.QSizePolicy(QtGui.QSizePolicy.Fixed, QtGui.QSizePolicy.Expanding)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(1)
        sizePolicy.setHeightForWidth(Container.sizePolicy().hasHeightForWidth())
        Container.setSizePolicy(sizePolicy)
        Container.setMinimumSize(QtCore.QSize(278, 0))
        self.verticalLayout = QtGui.QVBoxLayout(Container)
        self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))
        self.groupBox = QtGui.QGroupBox(Container)
        sizePolicy = QtGui.QSizePolicy(QtGui.QSizePolicy.Preferred, QtGui.QSizePolicy.Expanding)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.groupBox.sizePolicy().hasHeightForWidth())
        self.groupBox.setSizePolicy(sizePolicy)
        self.groupBox.setCheckable(True)
        self.groupBox.setChecked(True)
        self.groupBox.setObjectName(_fromUtf8("groupBox"))
        self.verticalLayout_2 = QtGui.QVBoxLayout(self.groupBox)
        self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))
        self.scrollArea = QtGui.QScrollArea(self.groupBox)
        sizePolicy = QtGui.QSizePolicy(QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Expanding)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(1)
        sizePolicy.setHeightForWidth(self.scrollArea.sizePolicy().hasHeightForWidth())
        self.scrollArea.setSizePolicy(sizePolicy)
        self.scrollArea.setWidgetResizable(True)
        self.scrollArea.setObjectName(_fromUtf8("scrollArea"))
        self.scrollAreaWidgetContents = QtGui.QWidget()
        self.scrollAreaWidgetContents.setGeometry(QtCore.QRect(0, 0, 234, 66))
        sizePolicy = QtGui.QSizePolicy(QtGui.QSizePolicy.Preferred, QtGui.QSizePolicy.Expanding)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.scrollAreaWidgetContents.sizePolicy().hasHeightForWidth())
        self.scrollAreaWidgetContents.setSizePolicy(sizePolicy)
        self.scrollAreaWidgetContents.setObjectName(_fromUtf8("scrollAreaWidgetContents"))
        self.verticalLayout_3 = QtGui.QVBoxLayout(self.scrollAreaWidgetContents)
        self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))
        spacerItem = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
        self.verticalLayout_3.addItem(spacerItem)
        self.scrollArea.setWidget(self.scrollAreaWidgetContents)
        self.verticalLayout_2.addWidget(self.scrollArea)
        self.horizontalLayout = QtGui.QHBoxLayout()
        self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))
        self.button_edit_events = QtGui.QPushButton(self.groupBox)
        sizePolicy = QtGui.QSizePolicy(QtGui.QSizePolicy.Maximum, QtGui.QSizePolicy.Fixed)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.button_edit_events.sizePolicy().hasHeightForWidth())
        self.button_edit_events.setSizePolicy(sizePolicy)
        font = QtGui.QFont()
        font.setItalic(True)
        self.button_edit_events.setFont(font)
        self.button_edit_events.setObjectName(_fromUtf8("button_edit_events"))
        self.horizontalLayout.addWidget(self.button_edit_events)
        self.check_track = QtGui.QCheckBox(self.groupBox)
        font = QtGui.QFont()
        font.setItalic(True)
        self.check_track.setFont(font)
        self.check_track.setObjectName(_fromUtf8("check_track"))
        self.horizontalLayout.addWidget(self.check_track)
        self.button_reset = QtGui.QPushButton(self.groupBox)
        font = QtGui.QFont()
        font.setItalic(True)
        self.button_reset.setFont(font)
        self.button_reset.setObjectName(_fromUtf8("button_reset"))
        self.horizontalLayout.addWidget(self.button_reset)
        self.button_remove_group = QtGui.QPushButton(self.groupBox)
        sizePolicy = QtGui.QSizePolicy(QtGui.QSizePolicy.Maximum, QtGui.QSizePolicy.Fixed)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.button_remove_group.sizePolicy().hasHeightForWidth())
        self.button_remove_group.setSizePolicy(sizePolicy)
        font = QtGui.QFont()
        font.setItalic(True)
        self.button_remove_group.setFont(font)
        self.button_remove_group.setObjectName(_fromUtf8("button_remove_group"))
        self.horizontalLayout.addWidget(self.button_remove_group)
        self.verticalLayout_2.addLayout(self.horizontalLayout)
        self.verticalLayout.addWidget(self.groupBox)

        self.retranslateUi(Container)
        QtCore.QObject.connect(self.button_edit_events, QtCore.SIGNAL(_fromUtf8("clicked()")), Container.edit_events)
        QtCore.QObject.connect(self.button_remove_group, QtCore.SIGNAL(_fromUtf8("clicked()")), Container.remove_group)
        QtCore.QObject.connect(self.check_track, QtCore.SIGNAL(_fromUtf8("toggled(bool)")), Container.toggle_tracking)
        QtCore.QObject.connect(self.button_reset, QtCore.SIGNAL(_fromUtf8("clicked()")), Container.reset_tracking)
        QtCore.QMetaObject.connectSlotsByName(Container)

    def retranslateUi(self, Container):
        Container.setWindowTitle(_translate("Container", "Form", None))
        self.groupBox.setTitle(_translate("Container", "Name", None))
        self.button_edit_events.setText(_translate("Container", "edit", None))
        self.check_track.setText(_translate("Container", "track", None))
        self.button_reset.setText(_translate("Container", "reset", None))
        self.button_remove_group.setText(_translate("Container", "remove", None))

