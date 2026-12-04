# Steady — Third-Party Software Notices

Copyright © 2026 Kartikkumar Bagilavaidya for the original Steady materials.
Third-party components remain the property of their respective authors
and are governed by their own licences.

This document identifies third-party software known to be used or bundled
by Steady. The exact inventory and licence texts must be checked against
each platform's final release archive. This notice is not a substitute
for the original licence texts.

## 1. PySide6, Shiboken6 and Qt

Steady uses PySide6 (Qt for Python) and the Qt framework.

The PySide6 and Shiboken6 Python packages provide licence alternatives
including LGPLv3 and GPLv3. The applicable licence for a particular Qt
module must be checked separately. Qt modules do not all necessarily
have the same licensing terms.

Official information:

- https://doc.qt.io/qtforpython-6/
- https://doc.qt.io/qt-6/licensing.html
- https://www.qt.io/licensing/

The v1.2.0 build environment used PySide6 6.12.0 and related Qt for Python
packages. The exact versions and modules included in each release must be
recorded in that release's component inventory.

### Qt Virtual Keyboard — important release-specific notice

Inspection of the v1.2.0 Linux bundle found Qt Virtual Keyboard libraries
and its platform input-context plugin.

Qt's licensing information identifies Qt Virtual Keyboard as GPLv3-only
for the relevant Qt Community Edition distribution. It is not used directly
by Steady's application source code.

Its presence in a release bundle requires a separate licensing assessment
and appropriate compliance for that component. It must not be treated as
an LGPL component merely because other PySide6 packages offer LGPL terms.

The v1.2.1 packaging process should exclude this unused component and
verify that it is absent from the final Linux, Windows and macOS bundles.
Do not remove libraries blindly: verify the resulting application works.

## 2. Qt Multimedia and FFmpeg

Steady uses Qt Multimedia for application audio features.

Qt Multimedia may use bundled FFmpeg components. FFmpeg and its individual
libraries have their own licences and notices. The exact FFmpeg version,
configuration and included libraries must be recorded for each release.

Runtime output from the inspected environment reported FFmpeg 9.0.1 and
an LGPL 2.1-or-later build. Verify the final platform bundles and include
the applicable FFmpeg licence and notices.

## 3. Matplotlib

Steady uses Matplotlib for plotting and visualising application data.

Matplotlib is distributed under its own BSD-compatible licence. Include
the licence text corresponding to the exact bundled version.

Official information:
https://matplotlib.org/stable/project/license.html

## 4. NumPy

NumPy may be included as a Matplotlib dependency. It is distributed under
the BSD 3-Clause licence. Include the corresponding licence text when
NumPy is present in a release bundle.

Official information:
https://numpy.org/doc/stable/license.html

## 5. Python

The application is built with Python. Python is distributed under the
Python Software Foundation licence and other notices applicable to
individual bundled components.

Official information:
https://docs.python.org/3/license.html

## 6. PyInstaller

PyInstaller is used to package Steady. PyInstaller is distributed under
GPLv2-or-later with a bootloader exception that permits bundling
applications made with the user's own code, subject to the licences of
the other bundled components.

Official information:
https://pyinstaller.org/en/stable/license.html

## 7. Fonts and other bundled assets

The release archives may contain fonts, image-format libraries, codecs
and other supporting components supplied by Python packages or Qt.

Each release must be inspected for these components. Their original
copyright and licence notices must be retained and distributed as
required by their respective licences.

## 8. Compliance and source materials

For each public release, the distributor must:

1. Record the exact versions of the included third-party packages,
   Qt modules, plugins, libraries, fonts and codecs for every platform.
2. Include the applicable copyright notices and complete licence texts.
3. Provide corresponding source materials or a legally sufficient
   source-code offer where an applicable licence requires it.
4. Preserve rights granted by LGPL, GPL and other third-party licences.
5. Ensure that the Steady EULA does not override or restrict those rights.
6. Provide any required instructions for replacing or relinking
   LGPL-covered libraries.

The proprietary Steady licence applies only to original Steady materials.
It does not replace or restrict a third-party component's licence.

## 9. Distribution and contact

Official Steady downloads:
https://github.com/kartikjbsky/Steady-Downloads

Rights holder:
Kartikkumar Bagilavaidya

Contact:
kartikjbsky@gmail.com

This notice is a working inventory. It must be completed with the exact
licence texts and release-specific component list before the relevant
binary distribution is published.
