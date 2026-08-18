"""
Model evaluation script - runs inference on test images and generates evaluation report.
"""

import logging
import time
from datetime import datetime
import statistics
import numpy as np
from PIL import Image
import torch

from src.model import ResNetClassifier
from src.utils import preprocess_image
from src.config import settings

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ModelEvaluator:
    """Evaluate model performance on test images."""

    def __init__(self):
        self.model = ResNetClassifier(device=settings.model_device)
        self.model.load()
        self.results = {
            "timestamp": datetime.now().isoformat(),
            "device": settings.model_device,
            "model_name": "ResNet50",
            "predictions": [],
            "latencies_ms": [],
            "confidence_scores": [],
        }

    def generate_test_image(self, image_num: int) -> Image.Image:
        """Generate a synthetic test image with random patterns."""
        size = (224, 224)
        arr = np.random.randint(0, 256, (size[0], size[1], 3), dtype=np.uint8)
        return Image.fromarray(arr, mode='RGB')

    def evaluate_image(self, image: Image.Image, image_name: str) -> dict:
        """Run inference on a single image and measure latency."""
        try:
            image_tensor = preprocess_image(image).to(self.model.device)

            with torch.no_grad():
                start_time = time.time()
                outputs = self.model.model(image_tensor)
                latency = (time.time() - start_time) * 1000

            probabilities = torch.nn.functional.softmax(outputs[0], dim=0)
            top_k = 5
            top_probs, top_indices = torch.topk(probabilities, top_k)

            predictions = []
            for i, (prob, idx) in enumerate(zip(top_probs, top_indices)):
                confidence = prob.item()
                class_name = self.model.labels[idx.item()]
                predictions.append({
                    "rank": i + 1,
                    "class": class_name,
                    "confidence": round(confidence, 4),
                    "class_id": int(idx.item())
                })

            self.results["latencies_ms"].append(latency)
            self.results["confidence_scores"].extend(top_probs.cpu().numpy().tolist())

            result = {
                "image": image_name,
                "latency_ms": round(latency, 2),
                "top_prediction": predictions[0]["class"],
                "top_confidence": predictions[0]["confidence"],
                "predictions": predictions
            }

            self.results["predictions"].append(result)
            logger.info(f"Evaluated {image_name}: {result['top_prediction']} ({result['top_confidence']})")

            return result

        except Exception as e:
            logger.error(f"Error evaluating {image_name}: {e}")
            return None

    def generate_report(self) -> str:
        """Generate markdown report of evaluation results."""
        latencies = self.results["latencies_ms"]
        confidence_scores = self.results["confidence_scores"]

        avg_latency = statistics.mean(latencies) if latencies else 0
        p50_latency = sorted(latencies)[len(latencies)//2] if latencies else 0
        p95_latency = sorted(latencies)[int(len(latencies)*0.95)] if latencies else 0
        p99_latency = sorted(latencies)[int(len(latencies)*0.99)] if latencies else 0
        
        avg_confidence = statistics.mean(confidence_scores) if confidence_scores else 0
        min_confidence = min(confidence_scores) if confidence_scores else 0
        max_confidence = max(confidence_scores) if confidence_scores else 0

        throughput = 1000 / avg_latency if avg_latency > 0 else 0

        report = f"""# Model Evaluation Report

**Evaluation Date:** {self.results['timestamp']}
**Model:** {self.results['model_name']}
**Device:** {self.results['device'].upper()}
**Total Images Evaluated:** {len(self.results['predictions'])}

---

## Performance Summary

Average Latency: {avg_latency:.2f} ms
P50 Latency: {p50_latency:.2f} ms
P95 Latency: {p95_latency:.2f} ms
P99 Latency: {p99_latency:.2f} ms
Throughput: {throughput:.2f} requests/second
Average Confidence: {avg_confidence:.4f}
Min Confidence: {min_confidence:.4f}
Max Confidence: {max_confidence:.4f}

---

## Prediction Details

"""

        for idx, pred in enumerate(self.results["predictions"], 1):
            if pred:
                report += f"\n### Image {idx}: {pred['image']}\n"
                report += f"- Latency: {pred['latency_ms']} ms\n"
                report += f"- Top Prediction: {pred['top_prediction']} ({pred['top_confidence']})\n"
                report += f"- Top 5 Predictions:\n"
                for p in pred["predictions"]:
                    report += f"  {p['rank']}. {p['class']} - {p['confidence']}\n"

        report += f"\n---\n\n## Summary\n\n"
        report += f"Successfully evaluated {len(self.results['predictions'])} images\n"
        report += f"Average inference time: {avg_latency:.2f} ms per image\n"
        report += f"Estimated throughput: {throughput:.1f} requests/second\n"

        return report

    def run_evaluation(self):
        """Run complete evaluation."""
        logger.info("Starting model evaluation...")
        logger.info(f"Device: {settings.model_device}")

        num_images = 5
        for idx in range(1, num_images + 1):
            logger.info(f"Generating and evaluating test image {idx}/{num_images}...")
            image = self.generate_test_image(idx)
            self.evaluate_image(image, f"test_image_{idx}.jpg")
            time.sleep(0.1)

        report = self.generate_report()

        with open("EVALUATION_RESULTS.md", "w") as f:
            f.write(report)

        logger.info("Evaluation complete! Results saved to EVALUATION_RESULTS.md")
        return report


if __name__ == "__main__":
    evaluator = ModelEvaluator()
    report = evaluator.run_evaluation()
