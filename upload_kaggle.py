import os
import json

# ============================================================
# CẤU HÌNH
# ============================================================
ZIP_FILE = r"D:\kaggle_upload\grit_rgba.zip"                # File zip đã nén sẵn
KAGGLE_USERNAME = "genguuu"                                 # Username Kaggle
DATASET_NAME = "grit-rgba"                                  # Tên dataset (slug), chỉ dùng chữ, số, dấu "-"
DATASET_TITLE = "grit-rgba 100k"                            # Tiêu đề hiển thị
KAGGLE_API_TOKEN = "KGAT_API_KEY_KAGGLE"  # API token (KGAT_...)
# ============================================================


def upload_zip_to_kaggle(
    zip_file: str,
    username: str,
    dataset_name: str,
    title: str,
    api_token: str,
    new: bool = True,
):
    """Upload file zip lên Kaggle dùng Python API trực tiếp."""

    # Set token qua biến môi trường (Kaggle 2.0 dùng KAGGLE_API_TOKEN)
    os.environ["KAGGLE_API_TOKEN"] = api_token

    from kaggle.api.kaggle_api_extended import KaggleApi

    api = KaggleApi()
    api.authenticate()
    print("🔑 Xác thực thành công.")

    zip_file = os.path.abspath(zip_file)
    zip_basename = os.path.basename(zip_file)
    zip_drive = os.path.splitdrive(zip_file)[0]
    size_gb = os.path.getsize(zip_file) / (1024**3)
    print(f"📦 File zip: {zip_basename} ({size_gb:.2f} GB)")

    # Tạo thư mục tạm trên cùng ổ đĩa, chứa hard link + metadata
    tmp_dir = os.path.join(zip_drive + os.sep, "_kaggle_upload_tmp")
    os.makedirs(tmp_dir, exist_ok=True)

    link_path = os.path.join(tmp_dir, zip_basename)
    metadata_path = os.path.join(tmp_dir, "dataset-metadata.json")

    try:
        # Hard link (0 byte thêm, chỉ tạo thêm tên trỏ tới cùng dữ liệu)
        if os.path.exists(link_path):
            os.remove(link_path)
        os.link(zip_file, link_path)
        print(f"🔗 Hard link tạo xong")

        # Tạo dataset-metadata.json
        metadata = {
            "title": title,
            "id": f"{username}/{dataset_name}",
            "licenses": [{"name": "CC0-1.0"}],
        }
        with open(metadata_path, "w") as f:
            json.dump(metadata, f, indent=2)

        # Upload
        if new:
            print("📤 Đang tạo dataset mới...")
            print("⏳ File lớn có thể mất vài giờ...")
            result = api.dataset_create_new(
                folder=tmp_dir,
                convert_to_csv=False,
                public=False,
            )
        else:
            print("🔄 Đang cập nhật dataset...")
            result = api.dataset_create_version(
                folder=tmp_dir,
                version_notes="Update data",
                convert_to_csv=False,
            )

        # In kết quả chi tiết
        print(f"\n📋 Kết quả API:")
        print(f"   Status: {getattr(result, 'status', 'N/A')}")
        print(f"   Error:  {getattr(result, 'error', 'N/A')}")
        print(f"   URL:    {getattr(result, 'url', 'N/A')}")
        print(f"   Ref:    {getattr(result, 'ref', 'N/A')}")
        print(f"   Full:   {result}")

        if getattr(result, 'error', None):
            print(f"\n❌ Lỗi: {result.error}")
        else:
            print(f"\n🎉 Thành công: https://www.kaggle.com/datasets/{username}/{dataset_name}")

    finally:
        # Dọn dẹp hard link và metadata (file gốc KHÔNG bị xoá)
        for f in [link_path, metadata_path]:
            if os.path.exists(f):
                os.remove(f)
        try:
            os.rmdir(tmp_dir)
        except OSError:
            pass
        print("🧹 Đã dọn dẹp")


if __name__ == "__main__":
    upload_zip_to_kaggle(
        zip_file=ZIP_FILE,
        username=KAGGLE_USERNAME,
        dataset_name=DATASET_NAME,
        title=DATASET_TITLE,
        api_token=KAGGLE_API_TOKEN,
        new=True,  # False nếu cập nhật version mới
    )