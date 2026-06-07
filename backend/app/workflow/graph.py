from psycopg_pool import AsyncConnectionPool
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver

from ..config import Settings
from .state import WorkflowState
from .nodes import (
    init_theme_node,
    generate_story_node,
    human_story_review_node,
    generate_storyboard_node,
    human_storyboard_review_node,
    generate_video_stub_node,
    complete_node,
)


def _story_router(state: WorkflowState) -> str:
    if state.get("human_decision") == "approve":
        return "generate_storyboard"
    if state.get("retry_count", 0) >= 3:
        return "generate_storyboard"
    return "generate_story"


def _storyboard_router(state: WorkflowState) -> str:
    if state.get("human_decision") == "approve":
        return "generate_video_stub"
    if state.get("retry_count", 0) >= 3:
        return "generate_video_stub"
    return "generate_storyboard"


async def build_graph() -> StateGraph:
    settings = Settings()
    conn_string = settings.database_url_sync.replace("+psycopg2", "")
    pool = AsyncConnectionPool(conninfo=conn_string, max_size=10, kwargs={"autocommit": True})
    await pool.open()
    checkpointer = AsyncPostgresSaver(pool)
    await checkpointer.setup()

    workflow = StateGraph(WorkflowState)

    workflow.add_node("init_theme", init_theme_node)
    workflow.add_node("generate_story", generate_story_node)
    workflow.add_node("human_story_review", human_story_review_node)
    workflow.add_node("generate_storyboard", generate_storyboard_node)
    workflow.add_node("human_storyboard_review", human_storyboard_review_node)
    workflow.add_node("generate_video_stub", generate_video_stub_node)
    workflow.add_node("complete", complete_node)

    workflow.add_edge(START, "init_theme")
    workflow.add_edge("init_theme", "generate_story")
    workflow.add_edge("generate_story", "human_story_review")

    workflow.add_conditional_edges(
        "human_story_review",
        _story_router,
        {
            "generate_storyboard": "generate_storyboard",
            "generate_story": "generate_story",
        },
    )

    workflow.add_edge("generate_storyboard", "human_storyboard_review")

    workflow.add_conditional_edges(
        "human_storyboard_review",
        _storyboard_router,
        {
            "generate_video_stub": "generate_video_stub",
            "generate_storyboard": "generate_storyboard",
        },
    )

    workflow.add_edge("generate_video_stub", "complete")
    workflow.add_edge("complete", END)

    return workflow.compile(
        checkpointer=checkpointer,
        interrupt_before=["human_story_review", "human_storyboard_review"],
    )


_graph = None


async def get_graph() -> StateGraph:
    global _graph
    if _graph is None:
        _graph = await build_graph()
    return _graph
