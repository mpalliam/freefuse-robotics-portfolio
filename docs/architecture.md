# Technical architecture and scope

## Original team system

The OmniBrain main README describes a three-stage producer-consumer system: capture reads video frames; inference runs perception and safety-related analysis; output produces annotated video and structured logs. Bounded queues favor responsive processing when input outpaces inference. Team components include YOLO object detection, ByteTrack tracking, monocular depth, motion history, trajectory prediction and collision-risk estimates.

My backend integration work covered the boundary between independently developed components, plus developer tooling and environment mapping. It did not constitute authorship of all the original computer-vision, policy, risk or simulator components.

### Adapter integration

The merged adapter change defined typed detection, policy-request and policy-response models, converted detection fields to policy inputs, and specified validation and coordinate-frame assumptions. The no-op HTTP stub enabled callers to exercise success/failure contracts independently from the policy/simulation environment. The conversion was a placeholder transform, not a calibrated robot-frame mapping.

### Startup diagnostics

The original CLI selected live, file and synthetic input modes. A dry run checked imports before startup, reducing integration debugging time. This is a development branch contribution; the linked commit is available in local Git history but not verified as part of main.

### Mapping

In the mapping branch, a bridge provided pose data from ORB-SLAM3 on a recorded video, a projector mapped pixel/depth observations using camera intrinsics and pose, and a top-down view accumulated detections. Stability changes rejected unreliable depth, smoothed per-track values and required repeated observations.

A real-time pose source was not ready for live streaming, so the fallback provided a fixed identity pose. That permits a **camera-relative visualization only**: camera motion invalidates the global consistency of accumulated positions. It must not be interpreted as verified SLAM. Mapping was designed to degrade gracefully if the upstream pose source was unavailable.

## Independent public-safe portfolio simulation

This repository contains new code and an invented scenario, not a fork or excerpt of sponsor source. It demonstrates the architectural ideas in isolation:

```mermaid
flowchart LR
    A["Synthetic observations"] --> B["Validate"]
    B -->|invalid| R["Reject + reason"]
    B -->|valid| C["Ideal camera projection"]
    C --> D["Illustrative offset"]
    D --> E["Mock accepted/unavailable response"]
    C --> F["Per-track EMA and hit count"]
    F --> G["Stable camera-relative preview"]
```

The projection assumes an ideal pinhole camera with invented metric depth z. For pixel (u,v) and camera intrinsics (fx,fy,cx,cy), the camera-frame coordinate is ((u−cx)z/fx, (v−cy)z/fy, z). The demonstration adds a fictional translation to illustrate changing target shape; no physical camera-to-base calibration is represented. The EMA is likewise a new illustrative choice; the demo's thresholds and numbers are not the sponsor values.

The mock preview accepts or rejects data but cannot send commands. The HTTP handler uses the Python standard library, not the original FastAPI implementation. The new OpenAPI spec is intentionally named and structured differently from the sponsor contract.

## Safety and intellectual property

The preview has no robot control, ROS integration, model weights, credentials, sponsor data, private screenshots, source code or deployment settings. Do not use synthetic coordinates or validation thresholds for a real robot. Original repository links may require access. Team contributions to perception, risk modeling and grasp research remain distinct from Mathew's backend contributions.
