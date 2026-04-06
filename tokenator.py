from PyQt5.QtWidgets import QMainWindow, QVBoxLayout, QHBoxLayout, QGridLayout, \
    QPushButton, QWidget, QFileDialog, QLabel, QSpinBox, QColorDialog, QScrollArea,\
    QComboBox, QDoubleSpinBox, QSizePolicy, QApplication
from PyQt5.QtPrintSupport import QPrinter, QPrintPreviewDialog
from PyQt5.QtGui import QPainter, QPen, QPageLayout, QPageSize, QColor, QPixmap
from PyQt5.QtCore import Qt, QMarginsF, QRect
import numpy as np

def main():
    app = QApplication([])
    main_window = MainWindow()
    main_window.show()
    app.exec()

def mm_to_px(printer: QPrinter, mm):
    return int(mm * printer.logicalDpiX() / 25.4)

class Token():
    def __init__(self, image=None, size=1, color=QColor("#000000"), n=1):
        self.image = image
        self.size = size
        self.color = color
        self.n = n
    
    def set_color(self, color:QColor):
        self.color = color

    def set_size(self, size:int):
        self.size = size

    def set_n(self, n:int):
        self.n = n

    def pixmap(self, size=200):
        size = int(size)
        raw = QPixmap(self.image)
        img_size = min(raw.height(), raw.width())
        rect = QRect(
            int((raw.width()-img_size)/2),
            int((raw.height()-img_size)/2),
            img_size,
            img_size
        )
        cropped = raw.copy(rect)
        return cropped.scaled(size, size,
                                Qt.AspectRatioMode.KeepAspectRatioByExpanding, 
                                Qt.TransformationMode.SmoothTransformation)
    

class MainWindow(QMainWindow):
    def __init__(self):
        self.items = []
        super().__init__()
        self.setWindowTitle('TokenatorInator')
        self.setMinimumSize(600, 400)
        widget = QWidget()
        self.setCentralWidget(widget)

        self.main_layout = QVBoxLayout()
        widget.setLayout(self.main_layout)

        self.top_row = QHBoxLayout()
        self.main_layout.addLayout(self.top_row)

        self.paper_size = QComboBox()
        self.top_row.addWidget(self.paper_size)
        self.paper_size.addItem('A3', QPrinter.PageSize.A3)
        self.paper_size.addItem('A4', QPrinter.PageSize.A4)
        self.paper_size.addItem('A5', QPrinter.PageSize.A5)
        self.paper_size.addItem('Letter', QPrinter.PageSize.Letter)
        self.paper_size.setCurrentText('A4')


        label = QLabel('Token:')
        label.setSizePolicy(QSizePolicy.Maximum, QSizePolicy.Maximum)
        self.top_row.addWidget(label)
        self.token_size = QSpinBox()
        self.token_size.setValue(20)
        self.token_size.setMinimum(10)
        self.token_size.setSuffix("mm")
        self.top_row.addWidget(self.token_size)

        label = QLabel('Border:')
        label.setSizePolicy(QSizePolicy.Maximum, QSizePolicy.Maximum)
        self.top_row.addWidget(label)
        self.border_width = QDoubleSpinBox()
        self.border_width.setValue(1)
        self.border_width.setMinimum(0)
        self.border_width.setSingleStep(0.1)
        self.border_width.setSuffix("mm")
        self.top_row.addWidget(self.border_width)

        label = QLabel('Margins:')
        label.setSizePolicy(QSizePolicy.Maximum, QSizePolicy.Maximum)
        self.top_row.addWidget(label)
        self.margin_size = QSpinBox()
        self.margin_size.setValue(20)
        self.margin_size.setMinimum(10)
        self.margin_size.setSuffix("mm")
        self.top_row.addWidget(self.margin_size)

        
        self.grid = QGridLayout()
        self.grid.setAlignment(Qt.AlignTop)
        self.grid.addWidget(QLabel('Image'), 0,1)
        self.grid.addWidget(QLabel('Size'), 0,2)
        self.grid.addWidget(QLabel('Amount'), 0,3)
        self.grid.addWidget(QLabel('Color'), 0,4)
        self.grid_container = QWidget()
        self.grid_container.setLayout(self.grid)
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidget(self.grid_container)
        self.scroll_area.setWidgetResizable(True)
        self.main_layout.addWidget(self.scroll_area)
        self.grid_container.hide()

        self.add_button = QPushButton('+')
        self.add_button.clicked.connect(self.add_item)
        self.main_layout.addWidget(self.add_button)

        self.bottom_row = QHBoxLayout()
        self.main_layout.addLayout(self.bottom_row)
        preview_button = QPushButton('Preview')
        preview_button.clicked.connect(self.preview)
        export_button = QPushButton('Export to pdf')
        export_button.clicked.connect(self.export)
        self.bottom_row.addWidget(preview_button)
        self.bottom_row.addWidget(export_button)


    def add_item(self):
        self.grid_container.show()
        files, _ = QFileDialog.getOpenFileNames(self, 'Choose an image', '', '*.png *.jpg')
        if not len(files):
            return
        for file in files:
            token = Token(file)
            self.items.append(token)
            
            row = self.grid.rowCount()
            label = QLabel()
            label_size = 100
            label.setPixmap(token.pixmap(label_size))
            label.setFixedSize(label_size, label_size)
            self.grid.addWidget(label, row, 1)

            size = QSpinBox()
            size.setValue(token.size)
            size.setMinimum(1)
            size.valueChanged.connect(token.set_size)
            self.grid.addWidget(size, row, 2)

            number = QSpinBox()
            number.setMinimum(1)
            number.setValue(token.n)
            number.valueChanged.connect(token.set_n)
            self.grid.addWidget(number, row, 3)

            color_button = QPushButton()
            color_button.setFixedSize(20, 20)
            color_button.setStyleSheet(f" background-color: {token.color.name()};")
            color_button.clicked.connect(self.pick_color(token, color_button))
            self.grid.addWidget(color_button, row, 4)

            del_button = QPushButton('X')
            del_button.setFixedSize(20, 20)
            del_button.clicked.connect(self.del_item([label, size, number, color_button, del_button], token))
            self.grid.addWidget(del_button, row, 0)


    def pick_color(self, token: Token, button: QPushButton):
        def func():
            color = QColorDialog.getColor(token.color)
            if color.isValid():
                token.set_color(color)
                button.setStyleSheet(f" background-color: {color.name()};")
        return func

    def del_item(self, widgets, token):
        def func():
            self.items.remove(token)
            for widget in widgets:
                widget.deleteLater()
        return func

    def render_token_sheet(self, printer:QPrinter):
        placed = 0
        def render_page(placed):
            matrix = np.zeros([rows,cols])
            for row in range(rows):
                for col in range(cols): 
                    # already taken
                    if matrix[row, col] == 1:
                        continue
                    # get next placeable
                    constraint = min(rows-row, cols-col)
                    for n in reversed(range(constraint)):
                        size = n+1
                        # no token of this size
                        if size not in tokens or not len(tokens[size]):
                            continue
                        # would overlap
                        fit = True
                        for mrow in range(row, row+size):
                            for mcol in range(col, col+size):
                                if matrix[mrow, mcol]:
                                    fit = False      
                        if not fit:
                            continue
                        # hurray!!!
                        pixmap, color = tokens[size].pop()
                        # draw on pixmap
                        width = border_width * size
                        x = col*grid_unit
                        y = row*grid_unit
                        painter.drawPixmap(x + width-1, y+width-1, pixmap)
                        # draw border
                        rect_x = x + width//2
                        rect_y = y + width//2
                        rect_size = grid_unit*size - width
                        pen = QPen(color, width)
                        pen.setJoinStyle(Qt.PenJoinStyle.MiterJoin)
                        painter.setPen(pen)
                        painter.drawRect(rect_x, rect_y, rect_size, rect_size)
                        # draw white separator
                        painter.setPen(QPen(Qt.white, mm_to_px(printer, 0.5)))
                        painter.drawRect(x,y,grid_unit*size,grid_unit*size)
                        # update matrix
                        for mrow in range(row, row+size):
                            for mcol in range(col, col+size):
                                matrix[mrow, mcol] = 1
                        placed += 1 
                        break
            if placed < total:
                printer.newPage()  
            return placed    


        tokens = dict()
        total = 0
        border_width = mm_to_px(printer, self.border_width.value())
        tsize = self.token_size.value()
        grid_unit = mm_to_px(printer, tsize)
        rows = printer.heightMM() // tsize
        cols = printer.widthMM() // tsize
        max_size = min(rows, cols)
        for token in self.items:
            if token.size > max_size:
                continue
            if token.size not in tokens:
                tokens[token.size] = []
            size = (grid_unit-border_width)*token.size + 1
            pixmap = token.pixmap(size)
            for _ in range(token.n):
                tokens[token.size].append((pixmap, token.color))
                total += 1

        painter = QPainter(printer)
        
        sizes = list(tokens.keys())
        sizes.sort(reverse=True)

        while placed < total:
            placed = render_page(placed)
        





    def get_printer(self):
        printer = QPrinter(QPrinter.HighResolution)
        printer.setPaperSize(QPrinter.A4)
        printer.setOutputFormat(QPrinter.PdfFormat)
        layout = QPageLayout()
        layout.setPageSize(QPageSize(self.paper_size.currentData()))
        m = self.margin_size.value()*2.5
        layout.setMargins(QMarginsF(m,m,m,m))

        printer.setPageLayout(layout)
        return printer
    
    def preview(self):
        printer = self.get_printer()
        preview = QPrintPreviewDialog(printer)
        preview.paintRequested.connect(lambda p: self.render_token_sheet(p))
        preview.exec_()

    def export(self):
        printer = self.get_printer()
        filename, _ = QFileDialog.getSaveFileName(self, 'Save', 'tokens.pdf', 'PDF Files (*.pdf)')
        printer.setOutputFileName(filename)
        self.render_token_sheet(printer)


if __name__ == '__main__':
    main()

