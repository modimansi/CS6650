import argparse
import time
from typing import List, Optional

import matplotlib.pyplot as plt
import numpy as np
import requests


def load_test(url: str, duration_seconds: int = 30, timeout_seconds: int = 10) -> List[float]:
	"""Run a simple sequential load test against the given URL.

	Args:
		url: Target URL to send GET requests to.
		duration_seconds: How long to run the test.
		timeout_seconds: Per-request timeout in seconds.

	Returns:
		A list of response times (in milliseconds) for each completed request.
	"""
	response_times_ms: List[float] = []
	end_time = time.time() + float(duration_seconds)

	print(f"Starting load test for {duration_seconds} seconds...\nTarget: {url}\n")

	while time.time() < end_time:
		try:
			request_start = time.time()
			response = requests.get(url, timeout=timeout_seconds)
			request_end = time.time()

			elapsed_ms = (request_end - request_start) * 1000.0
			response_times_ms.append(elapsed_ms)

			if response.status_code == 200:
				print(f"Request {len(response_times_ms)}: {elapsed_ms:.2f} ms")
			else:
				print(
					f"Request {len(response_times_ms)}: Failed with status {response.status_code} ({elapsed_ms:.2f} ms)"
				)
		except requests.exceptions.RequestException as exc:
			print(f"Request failed: {exc}")

	return response_times_ms


def plot_results(response_times_ms: List[float], save_path: Optional[str] = None) -> None:
	"""Plot histogram and scatter of response times.

	If save_path is provided, save the figure to disk; always display the plot window.
	"""
	if not response_times_ms:
		print("No response times recorded; nothing to plot.")
		return

	plt.figure(figsize=(12, 8))

	plt.subplot(2, 1, 1)
	plt.hist(response_times_ms, bins=50, alpha=0.7, color="blue")
	plt.xlabel("Response Time (ms)")
	plt.ylabel("Frequency")
	plt.title("Distribution of Response Times")

	plt.subplot(2, 1, 2)
	plt.scatter(range(len(response_times_ms)), response_times_ms, alpha=0.6)
	plt.xlabel("Request Number")
	plt.ylabel("Response Time (ms)")
	plt.title("Response Times Over Time")

	plt.tight_layout()

	if save_path:
		plt.savefig(save_path, dpi=150)
		print(f"Saved plot to: {save_path}")

	plt.show()


def print_statistics(response_times_ms: List[float]) -> None:
	"""Print summary statistics for response times."""
	if not response_times_ms:
		print("\nStatistics:\nNo successful requests recorded.")
		return

	avg = float(np.mean(response_times_ms))
	median = float(np.median(response_times_ms))
	p95 = float(np.percentile(response_times_ms, 95))
	p99 = float(np.percentile(response_times_ms, 99))
	max_rt = float(np.max(response_times_ms))

	print("\nStatistics:")
	print(f"Total requests: {len(response_times_ms)}")
	print(f"Average response time: {avg:.2f} ms")
	print(f"Median response time: {median:.2f} ms")
	print(f"95th percentile: {p95:.2f} ms")
	print(f"99th percentile: {p99:.2f} ms")
	print(f"Max response time: {max_rt:.2f} ms")


def parse_args() -> argparse.Namespace:
	parser = argparse.ArgumentParser(description="Simple load testing script for a single URL")
	parser.add_argument(
		"--url",
		required=True,
		help="Target URL, e.g. http://<EC2_PUBLIC_IP>:8080/albums",
	)
	parser.add_argument(
		"--duration",
		type=int,
		default=30,
		help="Duration of the test in seconds (default: 30)",
	)
	parser.add_argument(
		"--timeout",
		type=int,
		default=10,
		help="Per-request timeout in seconds (default: 10)",
	)
	parser.add_argument(
		"--save-plot",
		help="Optional file path to save the plot (e.g., results.png)",
		default=None,
	)
	return parser.parse_args()


def main() -> None:
	args = parse_args()
	response_times = load_test(args.url, duration_seconds=args.duration, timeout_seconds=args.timeout)
	plot_results(response_times, save_path=args.save_plot)
	print_statistics(response_times)


if __name__ == "__main__":
	main()


