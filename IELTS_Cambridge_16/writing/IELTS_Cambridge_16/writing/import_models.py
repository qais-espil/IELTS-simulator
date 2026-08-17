from pathlib import Path

import modal


BASE_MODEL_URL = (
    "https://drive.google.com/drive/folders/"
    "1OzFKxwW4HxiXO0XJhy8lFufsC4oG4tbx"
    "?usp=sharing"
)

LORA_URL = (
    "https://drive.google.com/drive/folders/"
    "1nvinBqZ1rJCLIKXbTxfhKie6SIEEl7LQ"
    "?usp=drive_link"
)

app = modal.App("ielts-model-import")

model_volume = modal.Volume.from_name("ielts-models")

download_image = (
    modal.Image.debian_slim(python_version="3.11")
    .uv_pip_install("gdown>=5.2")
)


@app.function(
    image=download_image,
    volumes={"/models": model_volume},
    timeout=10800,
    cpu=4,
    memory=8192,
)
def import_models():
    import json
    import shutil

    import gdown

    root = Path("/models")

    base_temp = root / "_base_download"
    lora_temp = root / "_lora_download"

    base_final = root / "base"
    lora_final = root / "lora"

    root.mkdir(parents=True, exist_ok=True)

    print("\n" + "=" * 60)
    print("DOWNLOADING GPT-OSS 20B BASE MODEL")
    print("=" * 60)

    shutil.rmtree(base_temp, ignore_errors=True)
    base_temp.mkdir(parents=True, exist_ok=True)

    base_files = gdown.download_folder(
        url=BASE_MODEL_URL,
        output=str(base_temp),
        quiet=False,
        use_cookies=False,
    )

    if not base_files:
        print(
            "Warning: gdown did not return a file list. "
            "The downloaded directory will still be inspected."
        )

    base_candidates = []

    for index_file in base_temp.rglob(
        "model.safetensors.index.json"
    ):
        candidate = index_file.parent

        if (candidate / "config.json").exists():
            base_candidates.append(candidate)

    base_candidates = list(dict.fromkeys(base_candidates))

    if len(base_candidates) != 1:
        raise RuntimeError(
            "Expected exactly one GPT-OSS Transformers model, "
            f"but found {len(base_candidates)}."
        )

    base_source = base_candidates[0]

    print("\nDetected base-model folder:")
    print(base_source)

    index_path = (
        base_source / "model.safetensors.index.json"
    )

    with index_path.open("r", encoding="utf-8") as file:
        index_data = json.load(file)

    weight_map = index_data.get("weight_map", {})

    if not weight_map:
        raise RuntimeError(
            "The model index contains no weight map."
        )

    expected_shards = sorted(set(weight_map.values()))

    missing_shards = [
        shard
        for shard in expected_shards
        if not (base_source / shard).exists()
    ]

    if missing_shards:
        raise RuntimeError(
            "The base model is incomplete. Missing files:\n"
            + "\n".join(
                f"- {shard}"
                for shard in missing_shards
            )
        )

    required_base_files = [
        "config.json",
        "model.safetensors.index.json",
        "tokenizer.json",
        "tokenizer_config.json",
    ]

    missing_base_files = [
        filename
        for filename in required_base_files
        if not (base_source / filename).exists()
    ]

    if missing_base_files:
        raise RuntimeError(
            "Required base-model files are missing:\n"
            + "\n".join(
                f"- {filename}"
                for filename in missing_base_files
            )
        )

    shutil.rmtree(base_final, ignore_errors=True)
    shutil.move(str(base_source), str(base_final))
    shutil.rmtree(base_temp, ignore_errors=True)

    print("\nBase model stored at:")
    print(base_final)

    print("\n" + "=" * 60)
    print("DOWNLOADING IELTS TASK 1 LORA")
    print("=" * 60)

    shutil.rmtree(lora_temp, ignore_errors=True)
    lora_temp.mkdir(parents=True, exist_ok=True)

    lora_files = gdown.download_folder(
        url=LORA_URL,
        output=str(lora_temp),
        quiet=False,
        use_cookies=False,
    )

    if not lora_files:
        print(
            "Warning: gdown did not return a file list. "
            "The downloaded directory will still be inspected."
        )

    adapter_configs = list(
        lora_temp.rglob("adapter_config.json")
    )

    if len(adapter_configs) != 1:
        raise RuntimeError(
            "Expected exactly one LoRA adapter, "
            f"but found {len(adapter_configs)}."
        )

    lora_source = adapter_configs[0].parent

    print("\nDetected LoRA folder:")
    print(lora_source)

    has_single_adapter = (
        lora_source / "adapter_model.safetensors"
    ).exists()

    has_sharded_adapter = bool(
        list(
            lora_source.glob(
                "adapter_model-*.safetensors"
            )
        )
    )

    if not has_single_adapter and not has_sharded_adapter:
        raise RuntimeError(
            "No LoRA adapter weights were found."
        )

    shutil.rmtree(lora_final, ignore_errors=True)
    shutil.move(str(lora_source), str(lora_final))
    shutil.rmtree(lora_temp, ignore_errors=True)

    adapter_config_path = (
        lora_final / "adapter_config.json"
    )

    with adapter_config_path.open(
        "r",
        encoding="utf-8",
    ) as file:
        adapter_config = json.load(file)

    original_base = adapter_config.get(
        "base_model_name_or_path"
    )

    print("\nOriginal LoRA base model:")
    print(original_base)

    adapter_config["base_model_name_or_path"] = (
        "/models/base"
    )

    with adapter_config_path.open(
        "w",
        encoding="utf-8",
    ) as file:
        json.dump(
            adapter_config,
            file,
            ensure_ascii=False,
            indent=2,
        )

    print("\nLoRA stored at:")
    print(lora_final)

    model_volume.commit()

    base_size = sum(
        file.stat().st_size
        for file in base_final.rglob("*")
        if file.is_file()
    )

    lora_size = sum(
        file.stat().st_size
        for file in lora_final.rglob("*")
        if file.is_file()
    )

    print("\n" + "=" * 60)
    print("IMPORT COMPLETED SUCCESSFULLY")
    print("=" * 60)

    print(
        f"\nBase model size: "
        f"{base_size / 1_000_000_000:.2f} GB"
    )

    print(
        f"LoRA size: "
        f"{lora_size / 1_000_000:.2f} MB"
    )

    print("\nPermanent locations:")
    print("/models/base")
    print("/models/lora")


@app.local_entrypoint()
def main():
    import_models.remote()
