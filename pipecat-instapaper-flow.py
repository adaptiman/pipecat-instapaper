"""Generated Pipecat Flow: Untitled

This file was generated from the visual flow editor.
Customize the function handlers to implement your flow logic.
"""

from pipecat_flows import (
    FlowArgs,
    FlowManager,
    FlowResult,
    FlowsFunctionSchema,
    NodeConfig,
)

# Type definitions
class ConnectInstapaperResult(FlowResult):
    """Result type for connect_instapaper function"""
    connected_to_instapaper: bool




# Node creation functions
def create_welcome_node() -> NodeConfig:
    """Create the Welcome node."""

    async def handle_move_to_next(args: FlowArgs, flow_manager: FlowManager) -> tuple[None, NodeConfig]:
        """Handler for move_to_next function"""
        # TODO: Implement function logic
        # Update flow_manager.state as needed
        return None, create_end_node()

    move_to_next_func = FlowsFunctionSchema(
        name="move_to_next",
        handler=handle_move_to_next,
        description="This function furthers the conversation.",
        properties={},
        required=[]
    )
    return NodeConfig(
        name="welcome",
        role_messages=[
            {
                "role": "system",
                "content": "You are an Instapaper Assistant who can help the user to navigate, read, highlight, archive, and delete Instapaper articles.  You must ALWAYS use the available functions to progress the conversation."
            }
        ],
        task_messages=[
            {
                "role": "system",
                "content": "Welcome the user."
            }
        ],
        functions=[move_to_next_func],
    )

def create_end_node() -> NodeConfig:
    """Create the End node."""
    return NodeConfig(
        name="end",
        task_messages=[
            {
                "role": "system",
                "content": "Thank the user and end the conversation politely."
            }
        ],
        post_actions=[
            {"type": "end_conversation"}
        ],
    )

def create_connect_to_instapaper_node() -> NodeConfig:
    """Create the Connect to Instapaper node."""

    async def handle_connect_instapaper(args: FlowArgs, flow_manager: FlowManager) -> tuple[ConnectInstapaperResult | None, NodeConfig]:
        """Handler for connect_instapaper function"""
        connected_to_instapaper: bool = args.get("connected_to_instapaper", False)
        # TODO: Implement function logic
        # Update flow_manager.state as needed
        return ConnectInstapaperResult(connected_to_instapaper=connected_to_instapaper), create_end_node()

    connect_instapaper_func = FlowsFunctionSchema(
        name="connect_instapaper",
        handler=handle_connect_instapaper,
        description="This function attempts to connect to Instapaper.",
        properties={
            "connected_to_instapaper": {
                "type": "boolean",
                "description": "indicates if the app is connected to Instapaper."
            }
        },
        required=["connected_to_instapaper"]
    )
    return NodeConfig(
        name="connect_to_instapaper",
        task_messages=[
            {
                "role": "system",
                "content": "This node connects to Instapaper."
            }
        ],
        functions=[connect_instapaper_func],
    )

# FlowManager Setup
#
# Initialize the FlowManager in your bot setup:
#
# async def run_bot(transport: BaseTransport, runner_args: RunnerArguments):
#     stt = DeepgramSTTService(api_key=os.getenv("DEEPGRAM_API_KEY"))
#     tts = CartesiaTTSService(api_key=os.getenv("CARTESIA_API_KEY"))
#     llm = create_llm()  # Your LLM service
#
#     context = LLMContext()
#     context_aggregator = LLMContextAggregatorPair(context)
#
#     pipeline = Pipeline([
#         transport.input(),
#         stt,
#         context_aggregator.user(),
#         llm,
#         tts,
#         transport.output(),
#         context_aggregator.assistant(),
#     ])
#
#     task = PipelineTask(pipeline, params=PipelineParams(allow_interruptions=True))
#
#     # Initialize FlowManager
#     flow_manager = FlowManager(
#         task=task,
#         llm=llm,
#         context_aggregator=context_aggregator,
#         transport=transport,
#         # global_functions=[],
#     )
#
#     @transport.event_handler("on_client_connected")
#     async def on_client_connected(transport, client):
#         logger.info("Client connected")
#         # Start the flow with the initial node
#         await flow_manager.initialize(create_welcome_node())
