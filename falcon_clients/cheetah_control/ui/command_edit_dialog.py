# -*- coding: utf-8 -*-

# Form implementation generated from reading ui file 'command_edit_dialog.ui'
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

class Ui_Command_Dialog(object):
    def setupUi(self, Command_Dialog):
        Command_Dialog.setObjectName(_fromUtf8("Command_Dialog"))
        Command_Dialog.resize(400, 420)
        self.buttonBox = QtGui.QDialogButtonBox(Command_Dialog)
        self.buttonBox.setGeometry(QtCore.QRect(20, 380, 351, 21))
        self.buttonBox.setOrientation(QtCore.Qt.Horizontal)
        self.buttonBox.setStandardButtons(QtGui.QDialogButtonBox.Cancel|QtGui.QDialogButtonBox.Ok)
        self.buttonBox.setCenterButtons(False)
        self.buttonBox.setObjectName(_fromUtf8("buttonBox"))
        self.label_group_name = QtGui.QLabel(Command_Dialog)
        self.label_group_name.setGeometry(QtCore.QRect(20, 20, 81, 21))
        self.label_group_name.setObjectName(_fromUtf8("label_group_name"))
        self.edit_group_name = QtGui.QLineEdit(Command_Dialog)
        self.edit_group_name.setGeometry(QtCore.QRect(100, 20, 161, 23))
        self.edit_group_name.setObjectName(_fromUtf8("edit_group_name"))
        self.edit_commands = QtGui.QTextEdit(Command_Dialog)
        self.edit_commands.setGeometry(QtCore.QRect(20, 180, 351, 191))
        self.edit_commands.setObjectName(_fromUtf8("edit_commands"))
        self.combo_command = QtGui.QComboBox(Command_Dialog)
        self.combo_command.setGeometry(QtCore.QRect(20, 70, 131, 23))
        self.combo_command.setObjectName(_fromUtf8("combo_command"))
        self.edit_parameters = QtGui.QLineEdit(Command_Dialog)
        self.edit_parameters.setGeometry(QtCore.QRect(160, 70, 181, 23))
        self.edit_parameters.setObjectName(_fromUtf8("edit_parameters"))
        self.button_add = QtGui.QPushButton(Command_Dialog)
        self.button_add.setGeometry(QtCore.QRect(350, 70, 21, 23))
        font = QtGui.QFont()
        font.setPointSize(14)
        font.setBold(True)
        font.setWeight(75)
        self.button_add.setFont(font)
        self.button_add.setObjectName(_fromUtf8("button_add"))
        self.label_command = QtGui.QLabel(Command_Dialog)
        self.label_command.setGeometry(QtCore.QRect(20, 50, 111, 20))
        self.label_command.setObjectName(_fromUtf8("label_command"))
        self.label_parameters = QtGui.QLabel(Command_Dialog)
        self.label_parameters.setGeometry(QtCore.QRect(160, 50, 181, 21))
        self.label_parameters.setObjectName(_fromUtf8("label_parameters"))
        self.label_command_editor = QtGui.QLabel(Command_Dialog)
        self.label_command_editor.setGeometry(QtCore.QRect(20, 160, 351, 21))
        self.label_command_editor.setObjectName(_fromUtf8("label_command_editor"))
        self.label_help = QtGui.QTextEdit(Command_Dialog)
        self.label_help.setGeometry(QtCore.QRect(20, 100, 351, 51))
        self.label_help.setStyleSheet(_fromUtf8("color: rgb(74, 74, 150);\n"
"font: oblique 9pt \"DejaVu Sans Mono\";\n"
"background-color: rgb(245, 240, 235);"))
        self.label_help.setFrameShape(QtGui.QFrame.NoFrame)
        self.label_help.setReadOnly(True)
        self.label_help.setObjectName(_fromUtf8("label_help"))

        self.retranslateUi(Command_Dialog)
        QtCore.QObject.connect(self.buttonBox, QtCore.SIGNAL(_fromUtf8("accepted()")), Command_Dialog.accept)
        QtCore.QObject.connect(self.buttonBox, QtCore.SIGNAL(_fromUtf8("rejected()")), Command_Dialog.reject)
        QtCore.QObject.connect(self.combo_command, QtCore.SIGNAL(_fromUtf8("currentIndexChanged(int)")), Command_Dialog.select_command)
        QtCore.QObject.connect(self.button_add, QtCore.SIGNAL(_fromUtf8("clicked()")), Command_Dialog.add_command)
        QtCore.QMetaObject.connectSlotsByName(Command_Dialog)

    def retranslateUi(self, Command_Dialog):
        Command_Dialog.setWindowTitle(_translate("Command_Dialog", "Dialog", None))
        self.label_group_name.setText(_translate("Command_Dialog", "Group name", None))
        self.button_add.setText(_translate("Command_Dialog", "+", None))
        self.label_command.setText(_translate("Command_Dialog", "Command", None))
        self.label_parameters.setText(_translate("Command_Dialog", "Parameters", None))
        self.label_command_editor.setText(_translate("Command_Dialog", "Command Editor", None))

