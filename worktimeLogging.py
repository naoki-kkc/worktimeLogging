import sys
import csv
from datetime import datetime
from PyQt6.QtWidgets import (QApplication, QMainWindow, QLineEdit, QTableWidget, 
                             QTableWidgetItem, QVBoxLayout, QWidget, QLabel, 
                             QHeaderView, QPushButton, QFileDialog, QMessageBox)
from PyQt6.QtCore import Qt, QTimer

class RightTopWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.task_count = 0  
        self.tasks = []      
        self.init_ui()
        self.init_timer()    

    def init_ui(self):
        self.setWindowTitle("作業ログ")
        window_width = 650  # 列が増えた（5列）ため、幅を広くしました
        window_height = 450  
        self.resize(window_width, window_height)

        # 画面右上に配置
        screen = QApplication.primaryScreen()
        screen_geometry = screen.geometry()
        x = screen_geometry.width() - window_width
        y = 0
        self.move(x, y)

        # メインのレイアウト作成
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)

        # 1. 入力欄のラベル
        input_label = QLabel("新規作業名を入力してEnter:", self)
        layout.addWidget(input_label)

        # 2. 作業名の入力欄
        self.task_input = QLineEdit(self)
        self.task_input.setPlaceholderText("例: ドキュメント作成")
        self.task_input.returnPressed.connect(self.add_task)
        layout.addWidget(self.task_input)

        # 3. 表形式の表示エリア (QTableWidget)
        self.task_table = QTableWidget(self)
        self.task_table.setColumnCount(5)  # ★ 3列から5列に変更
        # ★ 列名の順番を変更
        self.task_table.setHorizontalHeaderLabels(["No", "作業名", "作業開始日時", "作業終了日時", "経過時間"])
        
        # 表の見た目の調整
        header = self.task_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents) # No
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)          # 作業名（ここだけ伸縮）
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents) # 開始日時
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents) # 終了日時
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents) # 経過時間
        
        self.task_table.verticalHeader().setVisible(False)
        layout.addWidget(self.task_table)

        # 4. CSVエクスポートボタン
        self.export_button = QPushButton("csv_export", self)
        self.export_button.clicked.connect(self.export_to_csv)
        layout.addWidget(self.export_button)

    def init_timer(self):
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_times)
        self.timer.start(1000)

    def add_task(self):
        """入力欄でEnterが押されたときに実行される処理"""
        task_name = self.task_input.text().strip()
        
        if task_name:
            now = datetime.now()
            self.task_count += 1
            
            # 1つ前のタスクがある場合は「終了時刻」を確定させる
            if self.tasks:
                self.tasks[-1]['end_time'] = now
                # 1つ前のタスクの「作業終了日時」セルを更新する
                prev_row = self.task_table.rowCount() - 1
                end_str = now.strftime('%Y/%m/%d %H:%M:%S')
                end_item = QTableWidgetItem(end_str)
                end_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.task_table.setItem(prev_row, 3, end_item)

            # 新しいタスクのデータを保存
            task_info = {
                'no': self.task_count,
                'name': task_name,
                'start_time': now,
                'end_time': None
            }
            self.tasks.append(task_info)
            
            # テーブルに新しく1行追加
            current_row_count = self.task_table.rowCount()
            self.task_table.insertRow(current_row_count)
            
            # 0列目: No
            no_item = QTableWidgetItem(str(self.task_count))
            no_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.task_table.setItem(current_row_count, 0, no_item)
            
            # 1列目: 作業名
            name_item = QTableWidgetItem(task_name)
            self.task_table.setItem(current_row_count, 1, name_item)
            
            # 2列目: 作業開始日時 (★追加: yyyy/MM/dd hh:mm:ss 形式)
            start_str = now.strftime('%Y/%m/%d %H:%M:%S')
            start_item = QTableWidgetItem(start_str)
            start_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.task_table.setItem(current_row_count, 2, start_item)
            
            # 3列目: 作業終了日時 (★追加: 初期値はハイフン表示)
            end_item = QTableWidgetItem("----/--/-- --:--:--")
            end_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.task_table.setItem(current_row_count, 3, end_item)
            
            # 4列目: 経過時間 (初期値)
            time_item = QTableWidgetItem("000:00:00")
            time_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.task_table.setItem(current_row_count, 4, time_item)
            
            self.task_input.clear()
            self.update_times()

    def update_times(self):
        """各タスクの経過時間を計算して、表を更新する処理（1秒ごとに呼ばれる）"""
        now = datetime.now()
        
        for row_index, task in enumerate(self.tasks):
            if task['end_time'] is not None:
                elapsed_time = task['end_time'] - task['start_time']
            else:
                elapsed_time = now - task['start_time']
                
            total_seconds = int(elapsed_time.total_seconds())
            
            hours = total_seconds // 3600
            minutes = (total_seconds % 3600) // 60
            seconds = total_seconds % 60
            
            time_str = f"{hours:03d}:{minutes:02d}:{seconds:02d}"
            
            # 4列目（経過時間）の文字を書き換える
            time_item = QTableWidgetItem(time_str)
            time_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.task_table.setItem(row_index, 4, time_item)

    def export_to_csv(self):
        if not self.tasks:
            QMessageBox.warning(self, "警告", "エクスポートするデータがありません。")
            return

        default_filename = f"work_log_{datetime.now().strftime('%Y%m%d')}.csv"
        file_path, _ = QFileDialog.getSaveFileName(
            self, "CSVファイルを保存", default_filename, "CSV Files (*.csv);;All Files (*)"
        )

        if file_path:
            try:
                with open(file_path, 'w', newline='', encoding='utf-8-sig') as f:
                    writer = csv.writer(f)
                    # ★ CSVのヘッダーも5列分に変更
                    writer.writerow(["No", "作業名", "作業開始日時", "作業終了日時", "経過時間"])
                    
                    for row in range(self.task_table.rowCount()):
                        no = self.task_table.item(row, 0).text()
                        name = self.task_table.item(row, 1).text()
                        start_dt = self.task_table.item(row, 2).text() # ★追加
                        end_dt = self.task_table.item(row, 3).text()   # ★追加
                        time_str = self.task_table.item(row, 4).text()
                        
                        writer.writerow([no, name, start_dt, end_dt, time_str])
                        
                QMessageBox.information(self, "完了", "CSVファイルが正常に保存されました。")
            except Exception as e:
                QMessageBox.critical(self, "エラー", f"ファイルの保存に失敗しました:\n{str(e)}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = RightTopWindow()
    window.show()
    sys.exit(app.exec())