"""backend/guvenilirlik.py birim testleri ve main_onnx.run_pipeline karar akışı testleri."""
import os
import sys
import time
from pathlib import Path

import numpy as np
import pytest
from PIL import Image, ImageFilter

BACKEND = Path(__file__).resolve().parents[1] / "backend"
sys.path.insert(0, str(BACKEND))
import guvenilirlik as gv  # noqa: E402

CFG = {"gate": {"gate_v2": {"esik_yuzde": 61.2859}},
       "kalite": {"bulaniklik_min": 217.15, "parlaklik_min": 80.0, "parlaklik_max": 189.98},
       "guven": {"bitki_secilmedi": 0.9377, "bitki_secili": 0.9}}
LEAF_DIR = Path(r"C:\Users\Mert Ali\Downloads\PlantCity A Comprehensive Image Based on Multi Cro"
                r"\PlantCity A Comprehensive Image Based on Multi Cro\Images\test\test\Walnut Normal_leaf")


def _noise_image(seed: int = 0, mean: float = 128.0) -> np.ndarray:
    rng = np.random.default_rng(seed)
    return np.clip(rng.normal(mean, 40, (224, 224, 3)), 0, 255).astype(np.uint8)


def test_laplacian_matches_scipy_reflect():
    ndimage = pytest.importorskip("scipy.ndimage")
    g = np.random.default_rng(1).random((224, 224)).astype(np.float32) * 255
    assert gv.laplacian_var(g) == pytest.approx(float(ndimage.laplace(g).var()), rel=1e-5)


def test_tile_sharpness_matches_analysis_scipy():
    """Sunucudaki numpy ölçüsü, eşiğin seçildiği analiz betiğindeki (scipy) ölçüyle aynı olmalı."""
    ndimage = pytest.importorskip("scipy.ndimage")
    g = np.random.default_rng(2).random((224, 224)).astype(np.float32) * 255
    lap = ndimage.laplace(g)
    tiles = lap.reshape(8, 28, 8, 28).transpose(0, 2, 1, 3).reshape(64, -1)
    assert gv.tile_sharpness(g) == pytest.approx(float(np.percentile(tiles.var(1), 90)), rel=1e-5)


def test_sharp_object_on_plain_background_is_not_blurry():
    """Düz zemin üzerindeki net nesne: eski tüm-görüntü ölçüsü düşük, kare ölçüsü yüksek."""
    img = np.full((224, 224, 3), 150, np.uint8)
    img[56:168, 84:140] = _noise_image(seed=3)[56:168, 84:140]
    g = img.astype(np.float32) @ gv.GRAY
    assert gv.tile_sharpness(g) > gv.laplacian_var(g)
    assert gv.quality_problem(gv.quality(img), CFG) is None


def test_dark_image_reports_dark_not_blur():
    dark = (np.asarray(Image.fromarray(_noise_image()).filter(ImageFilter.GaussianBlur(8))) * 0.2).astype(np.uint8)
    assert gv.quality_problem(gv.quality(dark), CFG) == "dark"


def test_quality_detects_blur():
    sharp = _noise_image()
    blurred = np.asarray(Image.fromarray(sharp).filter(ImageFilter.GaussianBlur(8)))
    assert gv.quality_problem(gv.quality(sharp), CFG) is None
    assert gv.quality_problem(gv.quality(blurred), CFG) == "blur"


def test_quality_detects_dark_and_bright():
    assert gv.quality_problem(gv.quality(_noise_image(mean=30)), CFG) == "dark"
    assert gv.quality_problem(gv.quality(_noise_image(mean=235)), CFG) == "bright"


def test_quality_returns_rounded_numbers():
    q = gv.quality(_noise_image())
    assert set(q) == {"blur_score", "brightness"}
    assert all(isinstance(v, float) for v in q.values())


def test_gate_threshold_known_and_unknown_gate():
    assert gv.gate_threshold(CFG, "gate_v2.onnx") == pytest.approx(61.2859)
    assert gv.gate_threshold(CFG, "gate_v2.pth") == pytest.approx(61.2859)
    assert gv.gate_threshold(CFG, "baska_gate.onnx") == 50.0


@pytest.mark.parametrize("p,plant,expected", [(0.95, False, False), (0.93, False, True),
                                              (0.91, True, False), (0.89, True, True)])
def test_is_uncertain_uses_mode_specific_threshold(p, plant, expected):
    assert gv.is_uncertain(p, plant, CFG) is expected


def test_normalize_shape_and_values():
    x = gv.normalize(np.full((224, 224, 3), 255, np.uint8))
    assert x.shape == (1, 3, 224, 224) and x.dtype == np.float32
    assert x[0, 0, 0, 0] == pytest.approx((1 - 0.485) / 0.229, rel=1e-5)


def test_resize224_converts_mode_and_size():
    out = gv.resize224(Image.new("L", (640, 480), 100))
    assert out.shape == (224, 224, 3) and out.dtype == np.uint8


def test_load_config_rejects_missing_field(tmp_path):
    f = tmp_path / "c.json"
    f.write_text('{"gate": {}, "kalite": {}}', encoding="utf-8")
    with pytest.raises(ValueError):
        gv.load_config(str(f))


# ─── main_onnx karar akışı (gerçek ONNX modelleri) ──────────────────────────
@pytest.fixture(scope="module")
def mo():
    if not (BACKEND / "models" / "guvenilirlik.json").exists():
        pytest.skip("models/guvenilirlik.json yok")
    cwd = os.getcwd()
    os.chdir(BACKEND)
    try:
        import main_onnx
    finally:
        os.chdir(cwd)
    return main_onnx


def _leaf_photo() -> np.ndarray:
    """Kalite kontrolünden geçen ilk ceviz yaprağı (eşik val'in %1'ini bilerek reddeder; bazı görüntüler takılır)."""
    files = sorted(LEAF_DIR.glob("*.jpg"))[:20] if LEAF_DIR.exists() else []
    cfg = gv.load_config(str(BACKEND / "models" / "guvenilirlik.json"))
    for f in files:
        img = gv.resize224(Image.open(f))
        if gv.quality_problem(gv.quality(img), cfg) is None:
            return img
    pytest.skip("kalite kontrolünden geçen örnek yaprak görüntüsü yok")


def test_pipeline_default_gate_is_v2(mo):
    assert mo.GATE_FILE == "gate_v2.onnx"
    assert mo.GATE_THRESHOLD == pytest.approx(mo.CFG["gate"]["gate_v2"]["esik_yuzde"])


def test_pipeline_rejects_blurred_leaf(mo):
    img = np.asarray(Image.fromarray(_leaf_photo()).filter(ImageFilter.GaussianBlur(8)))
    with pytest.raises(mo.HTTPException) as e:
        mo.run_pipeline(img, None, time.perf_counter())
    assert e.value.status_code == 422
    assert e.value.detail["reason"] in ("quality", "unsupported")
    assert e.value.detail["retake"] is True


def test_pipeline_rejects_flat_gray_image(mo):
    with pytest.raises(mo.HTTPException) as e:
        mo.run_pipeline(np.full((224, 224, 3), 128, np.uint8), None, time.perf_counter())
    assert e.value.status_code == 422


def test_pipeline_returns_versions_and_status_for_leaf(mo):
    r = mo.run_pipeline(_leaf_photo(), "Walnut", time.perf_counter())
    assert r.status in ("ok", "retake")
    assert r.model_version.startswith("efficientnet_52_v4.onnx (sha256 ")
    assert r.gate_version.startswith("gate_v2.onnx (sha256 ")
    assert r.processing_ms > 0 and r.quality is not None and r.disclaimer
    assert r.plant_filter == "Walnut"
