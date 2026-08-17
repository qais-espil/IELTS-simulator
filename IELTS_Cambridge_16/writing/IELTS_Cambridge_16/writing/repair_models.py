from pathlib import Path

import modal


BASE_MODEL_REPO = "unsloth/gpt-oss-20b-unsloth-bnb-4bit"

LORA_URL = (
    "https://drive.google.com/drive/folders/"
    "1nvinBqZ1rJCLIKXbTxfhKie6SIEEl7LQ"
    "?usp=drive_link"
)

VOLUME_NAME = "ielts-models"

app = modal.App("ielts-model-repair")

model_volume = modal.Volume.from_name(
    VOLUME_NAME,
    create_if_missing=True,
)

download_image = (
    modal.Image.debian_slim(python_version="3.11")
    .uv_pip_install(
        "huggingface_hub[hf_xet]>=0.34",
        "gdown>=5.2",
    )
)


def merge_directory(source: Path, destination: Path) -> None:
    import shutil

    destination.mkdir(parents=True, exist_ok=True)

    for item in source.iterdir():
        target = destination / item.name

        if item.is_dir():
            if target.exists():
                merge_directory(item, target)
                try:
                    item.rmdir()
                except OSError:
                    pass
            else:
                shutil.move(str(item), str(target))
        else:
            if target.exists() and target.stat().st_size > 0:
                item.unlink(missing_ok=True)
            else:
                shutil.move(str(item), str(target))

    try:
        source.rmdir()
    except OSError:
        pass


@app.function(
    image=download_image,
    volumes={"/models": model_volume},
    timeout=10800,
    cpu=4,
    memory=8192,
)
def repair_base_model():
    try:
        import json
        import os

        from huggingface_hub import snapshot_download

        os.environ["HF_XET_HIGH_PERFORMANCE"] = "1"

        root = Path("/models")
        partial_path = root / "_base_download"
        final_path = root / "base"

        root.mkdir(parents=True, exist_ok=True)

        print("=" * 60)
        print("REPAIRING GPT-OSS 20B BASE MODEL")
        print("=" * 60)

        if partial_path.exists():
            print("\nFound partial files at /models/_base_download.")
            print("Moving them into /models/base...")

            if not final_path.exists():
                partial_path.rename(final_path)
            else:
                merge_directory(partial_path, final_path)

        final_path.mkdir(parents=True, exist_ok=True)

        print("\nDownloading only missing or incomplete files")
        print("from Hugging Face directly into Modal storage...")

        snapshot_download(
            repo_id=BASE_MODEL_REPO,
            repo_type="model",
            local_dir=str(final_path),
            max_workers=8,
        )

        index_path = final_path / "model.safetensors.index.json"

        if not index_path.exists():
            raise RuntimeError("model.safetensors.index.json is missing.")

        with index_path.open("r", encoding="utf-8") as file:
            index_data = json.load(file)

        expected_shards = sorted(
            set(index_data.get("weight_map", {}).values())
        )

        if not expected_shards:
            raise RuntimeError("The model index contains no model shards.")

        missing_shards = [
            shard
            for shard in expected_shards
            if not (final_path / shard).is_file()
        ]

        if missing_shards:
            raise RuntimeError(
                "Missing model shards:\n"
                + "\n".join(f"- {name}" for name in missing_shards)
            )

        required_files = [
            "config.json",
            "model.safetensors.index.json",
            "tokenizer.json",
            "tokenizer_config.json",
        ]

        missing_required = [
            filename
            for filename in required_files
            if not (final_path / filename).is_file()
        ]

        if missing_required:
            raise RuntimeError(
                "Missing required files:\n"
                + "\n".join(f"- {name}" for name in missing_required)
            )

        total_bytes = sum(
            path.stat().st_size
            for path in final_path.rglob("*")
            if path.is_file()
        )

        model_volume.commit()

        print("\n" + "=" * 60)
        print("BASE MODEL COMPLETED SUCCESSFULLY")
        print("=" * 60)
        print("\nStored at: /models/base")
        print(f"Weight shards: {len(expected_shards)}")
        print(f"Total size: {total_bytes / 1_000_000_000:.2f} GB")

        for shard in expected_shards:
            shard_path = final_path / shard
            print(
                f"- {shard}: "
                f"{shard_path.stat().st_size / 1_000_000_000:.2f} GB"
            )

    except Exception as exc:
        raise RuntimeError(f"{type(exc).__name__}: {exc}") from None


@app.function(
    image=download_image,
    volumes={"/models": model_volume},
    timeout=3600,
    cpu=2,
    memory=4096,
)
def import_lora():
    try:
        import json
        import shutil

        import gdown

        root = Path("/models")
        temporary_path = root / "_lora_download"
        final_path = root / "lora"

        if (
            (final_path / "adapter_config.json").is_file()
            and (
                (final_path / "adapter_model.safetensors").is_file()
                or bool(list(final_path.glob("adapter_model-*.safetensors")))
            )
        ):
            print("The LoRA already exists at /models/lora.")
            print("No new LoRA download is required.")
            return

        shutil.rmtree(temporary_path, ignore_errors=True)
        temporary_path.mkdir(parents=True, exist_ok=True)

        print("\n" + "=" * 60)
        print("DOWNLOADING IELTS TASK 1 LORA")
        print("=" * 60)

        gdown.download_folder(
            url=LORA_URL,
            output=str(temporary_path),
            quiet=False,
            use_cookies=False,
        )

        adapter_configs = list(
            temporary_path.rglob("adapter_config.json")
        )

        if len(adapter_configs) != 1:
            raise RuntimeError(
                "Expected exactly one adapter_config.json, "
                f"but found {len(adapter_configs)}."
            )

        source_path = adapter_configs[0].parent

        has_single_adapter = (
            source_path / "adapter_model.safetensors"
        ).is_file()

        has_sharded_adapter = bool(
            list(source_path.glob("adapter_model-*.safetensors"))
        )

        if not has_single_adapter and not has_sharded_adapter:
            raise RuntimeError("No LoRA adapter weights were found.")

        shutil.rmtree(final_path, ignore_errors=True)
        shutil.copytree(source_path, final_path)
        shutil.rmtree(temporary_path, ignore_errors=True)

        adapter_config_path = final_path / "adapter_config.json"

        with adapter_config_path.open("r", encoding="utf-8") as file:
            adapter_config = json.load(file)

        adapter_config["base_model_name_or_path"] = "/models/base"

        with adapter_config_path.open("w", encoding="utf-8") as file:
            json.dump(
                adapter_config,
                file,
                ensure_ascii=False,
                indent=2,
            )

        model_volume.commit()

        print("\nLORA IMPORTED SUCCESSFULLY")
        print("Stored at: /models/lora")

    except Exception as exc:
        raise RuntimeError(f"{type(exc).__name__}: {exc}") from None


@app.local_entrypoint()
def main():
    repair_base_model.remote()
    import_lora.remote()
