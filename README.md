# FreeFuse Robotics Capstone

A team capstone at Arizona State University exploring how computer vision can provide usable inputs to a simulated robotic grasp-and-place workflow.

**My role — Mathew Abraham Palliambil:** I built and tested interfaces between the vision and grasping components, developed a command-line entry point for OmniBrain, and implemented and tested parts of the environment-mapping workflow.

## The full project

OmniBrain processes live or recorded video. Its perception pipeline detects and tracks objects using YOLO and ByteTrack, estimates monocular depth, and maintains motion history. It also predicts trajectories, scores collision risk, and produces annotated video and structured logs. The capstone explored using perception outputs to guide grasp selection and simulated manipulation.

```mermaid
flowchart TD
    A["Live or recorded video"] --> B["Detection, tracking, and depth"]
    B --> C["Trajectory prediction and risk scoring"]
    B --> D["Environment mapping"]
    B --> E["Detection-to-policy adapter"]
    E --> F["Grasp policy and simulated manipulation"]
    C --> G["Annotated video and structured logs"]
```

The diagram shows the team’s system and intended integration points. The grasp adapter used a placeholder coordinate transform, and the HTTP prototype returned simulated outcomes for integration testing. These milestones demonstrate the component interfaces and validation behavior. A full simulation run is outside the evidence presented here.

## My contributions

| Area | What I built | What the team could verify |
| --- | --- | --- |
| **Vision-to-grasp interface** | Defined Pydantic models for vision detections, grasp-policy inputs, and policy responses. Implemented the converter and documented the payloads, validation rules, and coordinate frames. | The adapter suite contained 18 tests covering coordinate offsets, field preservation, and invalid inputs such as confidence values, pose dimensions, and retry counts. |
| **HTTP integration prototype** | Built a FastAPI stub with a health endpoint and configurable success or error responses. Authored the OpenAPI specification and Swagger examples. | Teammates could exercise the service contract with simulated outcomes while downstream components were being integrated. |
| **OmniBrain startup and diagnostics** | Built a unified Python CLI with live camera, recorded video, and synthetic input options. Added a dry run that checks imports for five pipeline modules before entering the processing loop. | Five unit tests covered argument parsing, the module import check, and clean exit from dry-run mode. |
| **Environment mapping** | Added an ORB-SLAM3 mapping bridge and integrated it into the vision pipeline on a development branch. Worked on projection stability and added an identity-pose fallback with a standalone live-mode test. | The fallback supported a live-mode mapping test when tracked camera poses were unavailable. Its output represents a fixed camera pose. |

## How the integration worked

1. The vision side produced a structured detection for a candidate object.
2. The adapter validated the detection and converted it into the shape expected by the grasp policy. The prototype used a fixed offset to exercise the conversion interface.
3. The response contract defined fields for success and failure so callers could handle outcomes consistently. The HTTP stub let teammates test those outcomes independently.

## Source history

These links point to the original FreeFuse team repositories. GitHub may require organization access to open them.

- **Robotic Vision & Diffusion Grasp Simulation** — [OpenAPI contract](https://github.com/FreeFuse-Inc/Robotic-Vision-Diffusion-Grasp-Simulation/commit/670b1e8) · [FastAPI stub](https://github.com/FreeFuse-Inc/Robotic-Vision-Diffusion-Grasp-Simulation/pull/3) · [Adapter schemas, converter, and tests](https://github.com/FreeFuse-Inc/Robotic-Vision-Diffusion-Grasp-Simulation/pull/6)
- **OmniBrain** — [Unified CLI](https://github.com/FreeFuse-Inc/omnibrain/commit/2d11d0a) · [Mapping integration](https://github.com/FreeFuse-Inc/omnibrain/commit/4b15f04) · [Live-mode mapping test](https://github.com/FreeFuse-Inc/omnibrain/commit/2c8a9f0)

The OmniBrain CLI and mapping references point to contributions verified on development branches in the local clone. The overall project was a team effort with FreeFuse and the ASU capstone team.
