import os
import logging

from dotenv import load_dotenv
from loguru import logger
from pipecat.audio.turn.smart_turn.base_smart_turn import SmartTurnParams
from pipecat.audio.turn.smart_turn.local_smart_turn_v3 import LocalSmartTurnAnalyzerV3
from pipecat.audio.vad.silero import SileroVADAnalyzer
from pipecat.pipeline.pipeline import Pipeline
from pipecat.pipeline.runner import PipelineRunner
from pipecat.pipeline.task import PipelineParams, PipelineTask
from pipecat.processors.aggregators.llm_context import LLMContext
from pipecat.processors.aggregators.llm_response_universal import LLMContextAggregatorPair
from pipecat.runner.types import RunnerArguments
from pipecat.runner.utils import create_transport
#from pipecat.services.cartesia.stt import CartesiaSTTService
#from pipecat.services.cartesia.tts import CartesiaTTSService
from pipecat.services.elevenlabs.stt import ElevenLabsRealtimeSTTService
from pipecat.services.elevenlabs.tts import ElevenLabsTTSService
from pipecat.services.google.llm import GoogleLLMService
from pipecat.transports.base_transport import BaseTransport, TransportParams
from pipecat.transports.daily.transport import DailyParams
from pipecat.transports.websocket.fastapi import FastAPIWebsocketParams
from pipecat.utils.text.markdown_text_filter import MarkdownTextFilter

from article_manager import ArticleManager

from pipecat_flows import (
    FlowArgs,
    FlowManager,
    FlowResult,
    FlowsFunctionSchema,
    NodeConfig,
)

logger = logging.getLogger(__name__)

load_dotenv(override=True)

transport_params = {
    "daily": lambda: DailyParams(
        audio_in_enabled=True,
        audio_out_enabled=True,
        vad_analyzer=SileroVADAnalyzer(),
        turn_analyzer=LocalSmartTurnAnalyzerV3(params=SmartTurnParams()),
    ),
    "twilio": lambda: FastAPIWebsocketParams(
        audio_in_enabled=True,
        audio_out_enabled=True,
        vad_analyzer=SileroVADAnalyzer(),
        turn_analyzer=LocalSmartTurnAnalyzerV3(params=SmartTurnParams()),
    ),
    "webrtc": lambda: TransportParams(
        audio_in_enabled=True,
        audio_out_enabled=True,
        vad_analyzer=SileroVADAnalyzer(),
        turn_analyzer=LocalSmartTurnAnalyzerV3(params=SmartTurnParams()),
    ),
}

########################################################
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
########################################################

# FlowManager Setup
def create_llm():
    """Create and return your LLM service instance"""
    return GoogleLLMService(
        api_key=os.getenv("GOOGLE_API_KEY"),
        model="gemini-2.0-flash-exp"
    )

async def run_bot(transport: BaseTransport, runner_args: RunnerArguments):
#    stt = CartesiaSTTService(api_key=os.getenv("CARTESIA_API_KEY"))
#    tts = CartesiaTTSService(api_key=os.getenv("CARTESIA_API_KEY"), voice_id=os.getenv("CARTESIA_VOICE_ID", "a0e99841-438c-4a64-b679-ae501e7d6091"))
    stt = ElevenLabsRealtimeSTTService(api_key=os.getenv("ELEVENLABS_API_KEY"))
    tts = ElevenLabsTTSService(
        api_key=os.getenv("ELEVENLABS_API_KEY", ""),
        voice_id=os.getenv("ELEVENLABS_VOICE_ID", ""),
    )

    llm = create_llm()

    context = LLMContext()
    context_aggregator = LLMContextAggregatorPair(context)

    pipeline = Pipeline([
        transport.input(),
        stt,
        context_aggregator.user(),
        llm,
        tts,
        transport.output(),
        context_aggregator.assistant(),
    ])

    task = PipelineTask(pipeline, params=PipelineParams(allow_interruptions=True))

    # Initialize FlowManager
    flow_manager = FlowManager(
        task=task,
        llm=llm,
        context_aggregator=context_aggregator,
        transport=transport
        # global_functions=[],
    )

    @transport.event_handler("on_client_connected")
    async def on_client_connected(transport, client):
        logger.info(f"Client connected")
        # Kick off the conversation.
        await flow_manager.initialize(create_welcome_node())

    @transport.event_handler("on_client_disconnected")
    async def on_client_disconnected(transport, client):
        logger.info(f"Client disconnected")
        await task.cancel()

    runner = PipelineRunner(handle_sigint=runner_args.handle_sigint)
    await runner.run(task)


async def bot(runner_args: RunnerArguments):
    """Main bot entry point compatible with Pipecat Cloud."""
    transport = await create_transport(runner_args, transport_params)
    await run_bot(transport, runner_args)


if __name__ == "__main__":
    from pipecat.runner.run import main
    main()
