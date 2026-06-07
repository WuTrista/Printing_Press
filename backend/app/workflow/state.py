from typing import Annotated, Any, Optional
from typing_extensions import TypedDict

from langgraph.graph.message import add_messages


class WorkflowState(TypedDict, total=False):
    # Project identity
    project_id: str
    thread_id: str

    # Theme / Input
    theme: str
    description: str

    # Story outputs
    story_id: Optional[str]
    world_setting: Optional[dict]
    characters: Optional[list[dict]]
    outline: Optional[list[dict]]
    plot_nodes: Optional[list[dict]]
    full_story: Optional[str]
    emotional_curve: Optional[list[dict]]
    hooks: Optional[list[str]]
    rhythm_optimized: Optional[bool]

    # Story review
    story_review: Optional[dict]

    # Storyboard outputs
    storyboard_id: Optional[str]
    shots: Optional[list[dict]]
    total_duration: Optional[int]

    # Storyboard review
    storyboard_review: Optional[dict]

    # Video stub outputs
    video_id: Optional[str]
    video_url: Optional[str]
    video_status: Optional[str]
    video_message: Optional[str]

    # Human-in-the-loop
    human_node: Optional[str]
    human_decision: Optional[str]
    human_modifications: Optional[str]
    human_edited_content: Optional[str]

    # Control
    error: Optional[str]
    retry_count: int

    # LangGraph messages (for compatibility)
    messages: Annotated[list, add_messages]
