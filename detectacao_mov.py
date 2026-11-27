import argparse
import os
import sys
import time

import cv2
import matplotlib.pyplot as plt
import numpy as np


IMAGE_EXTENSIONS = ("*.png", "*.jpg", "*.jpeg", "*.bmp")
HD_SIZE = (1280, 720)


def get_image_paths(image_folder):
    if not os.path.isdir(image_folder):
        raise ValueError(
            f"Pasta de imagens não encontrada: {image_folder}\n"
            "Use --imagens para informar o diretório correto."
        )
    paths = []
    for extension in IMAGE_EXTENSIONS:
        paths.extend(
            os.path.join(image_folder, name)
            for name in os.listdir(image_folder)
            if name.lower().endswith(extension[1:])
        )
    return sorted(set(paths), key=lambda path: os.path.basename(path).lower())


def load_images(image_paths):
    return [(path, cv2.imread(path)) for path in image_paths if cv2.imread(path) is not None]


def detect_movement(image_folder, area_threshold=500, output_folder="."):
    os.makedirs(output_folder, exist_ok=True)
    image_paths = get_image_paths(image_folder)
    if len(image_paths) < 2:
        raise ValueError("É necessário pelo menos duas imagens no diretório.")

    previous_gray = None
    detections = []
    print(f"Total de imagens: {len(image_paths)}")

    for frame_index, path in enumerate(image_paths):
        frame = cv2.imread(path)
        if frame is None:
            continue

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (21, 21), 0)

        if previous_gray is None:
            previous_gray = gray
            detections.append((frame_index, None))
            continue

        difference = cv2.absdiff(previous_gray, gray)
        _, binary = cv2.threshold(difference, 25, 255, cv2.THRESH_BINARY)
        binary = cv2.dilate(binary, None, iterations=2)
        contours, _ = cv2.findContours(
            binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )

        valid_detections = []
        for contour in contours:
            area = cv2.contourArea(contour)
            if area > area_threshold:
                x, y, width, height = cv2.boundingRect(contour)
                valid_detections.append((x, y, width, height, area))
                cv2.rectangle(frame, (x, y), (x + width, y + height), (0, 255, 0), 3)
                cv2.putText(
                    frame,
                    f"Movimento: {area:.0f}px",
                    (x, max(y - 10, 30)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 255, 0),
                    2,
                )

        if valid_detections:
            detections.append((frame_index, valid_detections))
            summary = "; ".join(
                f"({x}, {y}, {width}, {height})"
                for x, y, width, height, _ in valid_detections
            )
            print(
                f"Frame {frame_index}: {len(valid_detections)} objetos detectados; "
                f"limites={summary}"
            )
        else:
            detections.append((frame_index, []))
            print(f"Frame {frame_index}: movimento não detectado.")

        previous_gray = gray
        cv2.imwrite(os.path.join(output_folder, f"detection_{frame_index:03d}.jpg"), frame)

    return image_paths, detections


def track_movement(image_folder, area_threshold=500, output_folder="."):
    os.makedirs(output_folder, exist_ok=True)
    image_paths = get_image_paths(image_folder)
    if len(image_paths) < 2:
        raise ValueError("É necessário pelo menos duas imagens no diretório.")

    scale_factor = 0.25
    scaled_area_threshold = area_threshold * (scale_factor ** 2)
    previous_scaled_gray = None
    trajectories = []
    max_distance = 150
    original_size = None

    for path in image_paths:
        frame = cv2.imread(path)
        if frame is None:
            continue

        original_height, original_width = frame.shape[:2]
        original_size = (original_width, original_height)
        scaled = cv2.resize(
            frame,
            None,
            fx=scale_factor,
            fy=scale_factor,
            interpolation=cv2.INTER_AREA,
        )
        scaled_gray = cv2.cvtColor(scaled, cv2.COLOR_BGR2GRAY)
        scaled_gray = cv2.GaussianBlur(scaled_gray, (5, 5), 0)

        if previous_scaled_gray is None:
            previous_scaled_gray = scaled_gray
            continue

        difference = cv2.absdiff(previous_scaled_gray, scaled_gray)
        _, binary = cv2.threshold(difference, 20, 255, cv2.THRESH_BINARY)
        binary = cv2.dilate(binary, None, iterations=1)
        contours, _ = cv2.findContours(
            binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )

        current_centroids = []
        for contour in contours:
            if cv2.contourArea(contour) <= scaled_area_threshold:
                continue
            moments = cv2.moments(contour)
            if moments["m00"] != 0:
                center_x = int(moments["m10"] / moments["m00"] / scale_factor)
                center_y = int(moments["m01"] / moments["m00"] / scale_factor)
                current_centroids.append((center_x, center_y))

        assigned = set()
        if not trajectories:
            for centroid in current_centroids:
                trajectories.append([centroid])
        else:
            for trajectory in trajectories:
                if not trajectory:
                    continue
                last_point = trajectory[-1]
                best_index = -1
                best_distance = float("inf")
                for centroid_index, centroid in enumerate(current_centroids):
                    if centroid_index in assigned:
                        continue
                    distance = np.linalg.norm(
                        np.array(last_point, dtype=np.float32)
                        - np.array(centroid, dtype=np.float32)
                    )
                    if distance < max_distance and distance < best_distance:
                        best_distance = distance
                        best_index = centroid_index
                if best_index >= 0:
                    trajectory.append(current_centroids[best_index])
                    assigned.add(best_index)

            for centroid_index, centroid in enumerate(current_centroids):
                if centroid_index not in assigned:
                    trajectories.append([centroid])

        previous_scaled_gray = scaled_gray

    if original_size is None:
        raise ValueError("Nenhuma imagem válida foi encontrada.")

    original_width, original_height = original_size
    target_width, target_height = HD_SIZE
    canvas = np.zeros((target_height, target_width, 3), dtype=np.uint8)
    colors = [
        (0, 255, 255),
        (255, 0, 255),
        (255, 255, 0),
        (0, 165, 255),
        (255, 0, 100),
        (0, 255, 0),
    ]

    for trajectory_index, trajectory in enumerate(trajectories):
        if len(trajectory) < 2:
            continue
        color = colors[trajectory_index % len(colors)]
        for first, second in zip(trajectory, trajectory[1:]):
            first_hd = (
                int(first[0] * target_width / original_width),
                int(first[1] * target_height / original_height),
            )
            second_hd = (
                int(second[0] * target_width / original_width),
                int(second[1] * target_height / original_height),
            )
            cv2.arrowedLine(
                canvas,
                first_hd,
                second_hd,
                color,
                3,
                tipLength=0.25,
            )
            cv2.circle(canvas, first_hd, 5, (0, 0, 255), -1)
        cv2.circle(canvas, second_hd, 6, (0, 255, 0), -1)

    trajectory_path = os.path.join(output_folder, "trajetoria_movimento_hd.png")
    cv2.imwrite(trajectory_path, canvas)
    print(
        f"Mapa vetorial salvo em: {trajectory_path}; "
        f"{len(trajectories)} trajetórias identificadas"
    )
    return trajectory_path, trajectories


def high_boost_filter(image, gain=1.5, kernel_size=(15, 15)):
    image_float = image.astype(np.float32)
    blurred = cv2.GaussianBlur(image_float, kernel_size, 0)
    result = np.clip(gain * image_float - blurred, 0, 255).astype(np.uint8)
    return result


def demonstrate_filters(output_folder):
    os.makedirs(output_folder, exist_ok=True)
    image = np.zeros((300, 300), dtype=np.uint8)
    cv2.putText(image, "PDI", (50, 180), cv2.FONT_HERSHEY_SIMPLEX, 4.0, 255, 5)

    high_boost = high_boost_filter(image, gain=1.5)
    laplacian = cv2.Laplacian(image, cv2.CV_64F)
    laplacian = np.clip(np.abs(laplacian), 0, 255).astype(np.uint8)

    figure, axes = plt.subplots(1, 3, figsize=(18, 6))
    axes[0].imshow(image, cmap="gray")
    axes[0].set_title("Imagem original")
    axes[1].imshow(laplacian, cmap="gray")
    axes[1].set_title("Filtro passa-alta (Laplaciano)")
    axes[2].imshow(high_boost, cmap="gray")
    axes[2].set_title("Filtro High-Boost")
    for axis in axes:
        axis.axis("off")
    plt.tight_layout()

    comparison_path = os.path.join(output_folder, "comparacao_filtros.png")
    figure.savefig(comparison_path, dpi=150)
    plt.close(figure)
    cv2.imwrite(os.path.join(output_folder, "high_boost.png"), high_boost)
    cv2.imwrite(os.path.join(output_folder, "laplaciano.png"), laplacian)
    print(f"Comparação dos filtros salva em: {comparison_path}")


def compare_spatial_and_fft(output_folder):
    os.makedirs(output_folder, exist_ok=True)
    image_size = 2000
    image = np.zeros((image_size, image_size), dtype=np.uint8)
    cv2.putText(
        image,
        "FFT vs Espacial",
        (200, 1000),
        cv2.FONT_HERSHEY_SIMPLEX,
        6,
        255,
        15,
    )
    image = cv2.add(image, np.random.randint(0, 50, image.shape, dtype=np.uint8))

    kernel_size = 51
    kernel_1d = cv2.getGaussianKernel(kernel_size, 10)
    kernel = np.outer(kernel_1d, kernel_1d)
    kernel /= kernel.sum()

    start = time.perf_counter()
    spatial_result = cv2.filter2D(
        image, -1, kernel, borderType=cv2.BORDER_CONSTANT
    )
    spatial_time = time.perf_counter() - start

    start = time.perf_counter()
    padded_kernel = np.zeros_like(image, dtype=np.float32)
    padded_kernel[:kernel_size, :kernel_size] = kernel
    padded_kernel = np.roll(padded_kernel, -(kernel_size // 2), axis=(0, 1))
    image_fft = np.fft.fft2(image.astype(np.float32))
    kernel_fft = np.fft.fft2(padded_kernel)
    frequency_result = np.real(
        np.fft.ifft2(image_fft * kernel_fft)
    )
    frequency_result = np.clip(frequency_result, 0, 255).astype(np.uint8)
    frequency_time = time.perf_counter() - start

    print(f"Tempo convolução espacial: {spatial_time:.6f} s")
    print(f"Tempo domínio da frequência: {frequency_time:.6f} s")

    figure, axes = plt.subplots(1, 2, figsize=(12, 6))
    axes[0].imshow(spatial_result, cmap="gray")
    axes[0].set_title("Convolução espacial")
    axes[1].imshow(frequency_result, cmap="gray")
    axes[1].set_title("Filtragem por FFT")
    for axis in axes:
        axis.axis("off")
    plt.tight_layout()

    comparison_path = os.path.join(output_folder, "comparacao_convolucao_fft.png")
    figure.savefig(comparison_path, dpi=150)
    plt.close(figure)
    print(f"Comparação FFT/espacial salva em: {comparison_path}")
    return spatial_time, frequency_time


def create_demo_video(image_folder, detections, output_folder, fps=5):
    os.makedirs(output_folder, exist_ok=True)
    video_path = os.path.join(output_folder, "demonstracao.movimento.mp4")
    writer = None

    for frame_index, path in enumerate(get_image_paths(image_folder)):
        frame = cv2.imread(path)
        if frame is None:
            continue

        detection = dict(detections).get(frame_index)
        for x, y, width, height, area in detection or []:
            cv2.rectangle(frame, (x, y), (x + width, y + height), (0, 255, 0), 3)
            cv2.putText(
                frame,
                f"Movimento: {area:.0f}px",
                (x, max(y - 10, 30)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 0),
                2,
            )

        cv2.putText(
            frame,
            f"Frame {frame_index}",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (255, 255, 0),
            2,
        )
        if writer is None:
            height, width = frame.shape[:2]
            writer = cv2.VideoWriter(
                video_path,
                cv2.VideoWriter_fourcc(*"mp4v"),
                fps,
                (width, height),
            )
        writer.write(frame)

    if writer is not None:
        writer.release()
        print(f"Vídeo demonstrativo salvo em: {video_path}")
    return video_path


def main():
    parser = argparse.ArgumentParser(
        description="Detecção de movimento e análise de processamento digital de imagens"
    )
    parser.add_argument(
        "--imagens",
        default=os.path.join(
            os.path.dirname(os.path.abspath(sys.argv[0])), "image_folder"
        ),
        help="Pasta com imagens sequenciais",
    )
    parser.add_argument(
        "--saida",
        default=os.path.join(
            os.path.dirname(os.path.abspath(sys.argv[0])), "resultados"
        ),
        help="Pasta de saída dos resultados",
    )
    parser.add_argument(
        "--area",
        type=int,
        default=500,
        help="Área mínima em pixels",
    )
    args = parser.parse_args()

    os.makedirs(args.saida, exist_ok=True)
    _, detections = detect_movement(args.imagens, args.area, args.saida)
    track_movement(args.imagens, args.area, args.saida)
    create_demo_video(args.imagens, detections, args.saida)
    demonstrate_filters(args.saida)
    compare_spatial_and_fft(args.saida)

    print("\nExecução concluída.")
    print(f"Resultados disponíveis em: {args.saida}")


if __name__ == "__main__":
    main()
