# OverStim - Source code

* [Codeberg repository](https://codeberg.org/pharmercy/OverStim)
* [Issues list](https://codeberg.org/pharmercy/OverStim/issues) with planned features and open bugs

## How to run the program from source

1. Clone the repository:
   ```shell
   git clone https://codeberg.org/pharmercy/OverStim.git
   cd OverStim
   ```

2. Set up a virtual environment:
   ```shell
   python -m venv venv
   venv\Scripts\activate
   ```

3. Install dependencies:
   ```shell
   pip install -r requirements.txt
   ```

4. Run the program:
   ```shell
   python OverStim.pyw
   ```

## How to create an executable and an installer

1. Install PyInstaller:
   ```shell
   pip install pyinstaller
   ```

2. Install Inno Setup after downloading it from the [official website](http://www.jrsoftware.org/isinfo.php).

3. Add the Inno Setup installation directory to the `Path` variable. In the Windows start menu, open "Edit environment
   variables for your account". Select `Path` and click "Edit...". Click "New" and enter
   `C:\Program Files (x86)\Inno Setup 6`. Click OK twice. Make sure to restart your terminal.

4. Update the version number in `overstim\version.txt`, if desired.

5. Run the build script which will call PyInstaller and Inno Setup:
   ```shell
   build_and_package.ps1
   ```

The executable will be located in the `dist` directory. Temporary files will be located in the `build` directory. The
installer will be located in the `output` directory.
