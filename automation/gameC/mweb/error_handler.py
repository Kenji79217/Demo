import os
import traceback

def handle_test_failure(e, page, current_file):

    abs_path = os.path.abspath(current_file)
    name_only = os.path.splitext(os.path.basename(abs_path))[0]
    case_id = name_only.split("_")[0]
    
    # 建立 /report 資料夾
    output_dir = os.path.join(os.path.dirname(abs_path), "report")
    os.makedirs(output_dir, exist_ok=True)

    # 產出路徑
    fail_img_filename = os.path.join(output_dir, f"{case_id}_FAIL_{name_only}.png")
    report_filename = os.path.join(output_dir, f"{case_id}_FAIL_{name_only}.html")

    # 擷取畫面
    page.screenshot(path=fail_img_filename)

    error_trace = traceback.format_exc()
    print("❌ 測試失敗：")
    print(error_trace)

    # 寫入 HTML 錯誤報告
    with open(report_filename, "w", encoding="utf-8") as f:
        f.write(f"<html><head><meta charset='utf-8'><title>{case_id}</title></head><body>")
        f.write(f"<h2>❌ 測試失敗報告 - {name_only}</h2>")
        f.write("<p><strong>錯誤訊息：</strong></p>")
        f.write(f"<pre>{error_trace}</pre>")
        f.write("<p><strong>當下截圖：</strong></p>")
        f.write(f"<img src='{os.path.basename(fail_img_filename)}' width='400'>")
        f.write("</body></html>")

    # 額外印出報告檔案名稱
    print(f"➡️ 已產出錯誤報告：{os.path.basename(report_filename)}")

    raise e
