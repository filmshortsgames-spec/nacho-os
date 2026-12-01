"""Usa PyQt6 si está, si no PyQt5 (mismo código para Debian 11 en adelante)."""
try:
    from PyQt6 import QtCore, QtGui, QtSvg, QtWidgets  # noqa: F401
    QAction = QtGui.QAction
    QT6 = True
except ImportError:
    from PyQt5 import QtCore, QtGui, QtSvg, QtWidgets  # noqa: F401
    QAction = QtWidgets.QAction
    QT6 = False
