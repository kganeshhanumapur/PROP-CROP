"""
Real TensorFlow MobileNetV2 Transfer-Learning Trainer for PROP CROP.

Trains on the PlantVillage color dataset (38 classes) from:
- A local extracted folder (--data-dir), OR
- Directly from C:\\Users\\priya\\Downloads\\archive.zip (--zip-path), extracting
  'plantvillage dataset/color/' cleanly to a local cache directory.
"""

import argparse
import json
import os
import random
import sys
import zipfile

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

DEFAULT_ZIP = r"C:\Users\priya\Downloads\archive.zip"
DEFAULT_CACHE_DIR = os.path.join(os.path.expanduser("~"), ".cache", "prop_crop", "plantvillage_color")


def extract_plantvillage_from_zip(zip_path: str, out_dir: str, max_per_class: int = 180) -> str:
    """Extract plantvillage dataset/color/* from archive.zip into class subdirectories."""
    if not os.path.exists(zip_path):
        raise FileNotFoundError(f"PlantVillage archive not found at: {zip_path}")

    prefix = "plantvillage dataset/color/"
    os.makedirs(out_dir, exist_ok=True)

    with zipfile.ZipFile(zip_path, "r") as zf:
        by_class: dict[str, list[str]] = {}
        for name in zf.namelist():
            if not name.startswith(prefix) or name.endswith("/"):
                continue
            rel = name[len(prefix):]
            parts = rel.split("/")
            if len(parts) != 2:
                continue
            cls_name, fname = parts
            if not fname.lower().endswith((".jpg", ".jpeg", ".png")):
                continue
            by_class.setdefault(cls_name, []).append(name)

        rng = random.Random(42)
        extracted_total = 0
        for cls_name, entries in sorted(by_class.items()):
            cls_dir = os.path.join(out_dir, cls_name)
            os.makedirs(cls_dir, exist_ok=True)
            entries_sorted = sorted(entries)
            if max_per_class > 0 and len(entries_sorted) > max_per_class:
                rng.shuffle(entries_sorted)
                selected = entries_sorted[:max_per_class]
            else:
                selected = entries_sorted

            existing = set(os.listdir(cls_dir))
            for entry in selected:
                fname = os.path.basename(entry)
                if fname not in existing:
                    with zf.open(entry) as src, open(os.path.join(cls_dir, fname), "wb") as dst:
                        dst.write(src.read())
                extracted_total += 1

    print(f"Prepared {len(by_class)} PlantVillage classes ({extracted_total} images) in {out_dir}")
    return out_dir


def train_model(data_dir: str, model_out: str, indices_out: str, epochs: int = 6, batch_size: int = 32):
    import tensorflow as tf
    from tensorflow.keras import layers, models
    from tensorflow.keras.applications import MobileNetV2

    img_size = (224, 224)
    train_ds = tf.keras.utils.image_dataset_from_directory(
        data_dir,
        validation_split=0.2,
        subset="training",
        seed=42,
        image_size=img_size,
        batch_size=batch_size,
    )
    val_ds = tf.keras.utils.image_dataset_from_directory(
        data_dir,
        validation_split=0.2,
        subset="validation",
        seed=42,
        image_size=img_size,
        batch_size=batch_size,
    )

    class_names = list(train_ds.class_names)
    autotune = tf.data.AUTOTUNE
    train_ds = train_ds.prefetch(buffer_size=autotune)
    val_ds = val_ds.prefetch(buffer_size=autotune)

    data_aug = tf.keras.Sequential(
        [
            layers.RandomFlip("horizontal"),
            layers.RandomRotation(0.1),
            layers.RandomZoom(0.1),
        ],
        name="augmentation",
    )

    base_model = MobileNetV2(input_shape=(224, 224, 3), include_top=False, weights="imagenet")
    base_model.trainable = False

    inputs = layers.Input(shape=(224, 224, 3))
    x = data_aug(inputs)
    x = layers.Rescaling(1.0 / 127.5, offset=-1.0, name="mobilenet_rescale")(x)
    x = base_model(x, training=False)
    x = layers.GlobalAveragePooling2D()(x)
    x = layers.Dropout(0.3)(x)
    x = layers.Dense(256, activation="relu")(x)
    x = layers.Dropout(0.2)(x)
    outputs = layers.Dense(len(class_names), activation="softmax")(x)

    model = models.Model(inputs, outputs, name="prop_crop_plantvillage_mobilenetv2")
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1e-3),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )

    callbacks = [
        tf.keras.callbacks.EarlyStopping(monitor="val_accuracy", patience=2, restore_best_weights=True),
    ]

    history = model.fit(train_ds, validation_data=val_ds, epochs=epochs, callbacks=callbacks, verbose=2)
    val_loss, val_acc = model.evaluate(val_ds, verbose=0)

    os.makedirs(os.path.dirname(model_out), exist_ok=True)
    model.save(model_out)
    with open(indices_out, "w", encoding="utf-8") as f:
        json.dump(
            {
                "classes": class_names,
                "num_classes": len(class_names),
                "val_accuracy": round(float(val_acc), 4),
                "val_loss": round(float(val_loss), 4),
                "epochs_run": len(history.history.get("loss", [])),
                "dataset": "PlantVillage (color) - 38 classes",
                "backbone": "MobileNetV2 (ImageNet transfer learning)",
            },
            f,
            indent=2,
        )

    print(f"Saved MobileNetV2 model to {model_out} | classes={len(class_names)} | val_accuracy={val_acc:.4f}")
    return history


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train PROP CROP MobileNetV2 on PlantVillage dataset.")
    parser.add_argument("--zip-path", default=DEFAULT_ZIP)
    parser.add_argument("--data-dir", default=DEFAULT_CACHE_DIR)
    parser.add_argument("--max-per-class", type=int, default=180, help="Images per class to extract (0 = all 54,305)")
    parser.add_argument("--model-out", default=os.path.join(os.path.dirname(__file__), "models", "crop_mobilenetv2.keras"))
    parser.add_argument("--indices-out", default=os.path.join(os.path.dirname(__file__), "models", "class_indices.json"))
    parser.add_argument("--epochs", type=int, default=6)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--refresh-from-zip", action="store_true", help="Re-sync images from --zip-path up to --max-per-class")
    args = parser.parse_args()

    if args.refresh_from_zip or not os.path.exists(args.data_dir) or len(os.listdir(args.data_dir)) < 10:
        extract_plantvillage_from_zip(args.zip_path, args.data_dir, max_per_class=args.max_per_class)

    train_model(args.data_dir, args.model_out, args.indices_out, epochs=args.epochs, batch_size=args.batch_size)
