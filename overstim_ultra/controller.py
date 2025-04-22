import configparser
import threading
import winsound
import logging
import asyncio
import json
import time
import sys
import os
import re

from buttplug import Client, WebsocketConnector, ProtocolSpec

from owstate import OverwatchStateTracker
from vibe import VibeManager


def clamp_value(value, max_value, min_value=0, value_name="value"):
    if value > max_value:
        value = max_value
    elif value < min_value:
        logging.info(f"Tried to set {value_name} to {value} but it cannot be lower than {min_value}. Setting it to {min_value}.")
        value = min_value
    return value


def round_value_to_nearest_step(value, step):
    digits_to_round_to = len(str(float(step)).split(".")[1])
    return round(step * round(value / step, 0), digits_to_round_to)


def get_devices():
    return [device for device in client.devices.values() if device.name not in EXCLUDED_DEVICE_NAMES]


def update_device_count(last_device_count):
    current_device_count = len(get_devices())
    if current_device_count != last_device_count:
        window["-DEVICE_COUNT-"].update(current_device_count)
        return current_device_count


class Controller:
    def __init__(self) -> None:
        self.start_event = threading.Event()
        self.stop_request = False
        self.shutdown_request = False
        self.shutdown_complete = False

    def start(self) -> None:
        self.start_event.set()

    def stop(self) -> None:
        logging.info("Waiting for stop ...")
        self.stop_request = True

    def shutdown(self) -> None:
        self.shutdown_request = True
        self.stop()
        self.start()  # Make sure the program is not stuck waiting for the start event

    def run(self) -> None:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            loop.run_until_complete(self.loop_1())
        except Exception as e:
            logging.critical(f'{type(e).__name__}: {e}')
        finally:
            loop.close()
        self.shutdown_complete = True
        logging.info("OverStim is stopped permanently.")

    async def loop_1(self) -> None:
        while not self.shutdown_request:
            logging.info("Waiting for start ...")
            self.start_event.wait()
            self.start_event.clear()
            logging.info("OverStim is started.")
            await self.loop_2()
            logging.info("OverStim is stopped.")

    async def loop_2(self) -> None:
        client = Client("OverStim Ultra", ProtocolSpec.v3)
        vibe_manager = VibeManager()
        player = OverwatchStateTracker()

        # Read config file
        config_parser = configparser.ConfigParser()
        config_parser.read(os.path.join(os.path.dirname(os.path.dirname(__file__)), "config.ini"))
        config = config_parser["OverStim"]

        # Define global constants
        BEEP_ENABLED = config.getboolean("BEEP_ENABLED")
        USING_INTIFACE = config.getboolean("USING_INTIFACE")
        MAX_VIBE_INTENSITY = clamp_value(config.getfloat("MAX_VIBE_INTENSITY"), 1, value_name="MAX_VIBE_INTENSITY")
        SCALE_ALL_INTENSITIES_BY_MAX_INTENSITY = config.getboolean("SCALE_ALL_INTENSITIES_BY_MAX_INTENSITY")
        EXCLUDED_DEVICE_NAMES = json.loads(config.get("EXCLUDED_DEVICE_NAMES"))

        # Define constants
        CONTINUOUS_SCANNING = config.getboolean("CONTINUOUS_SCANNING")
        WEBSOCKET_ADDRESS = config["WEBSOCKET_ADDRESS"]
        WEBSOCKET_PORT = config["WEBSOCKET_PORT"]

        # Initialize variables
        scanning = False

        # Set up GUI
        logging.info("Ensure you read READ_BEFORE_USING.txt before using this program.")

        # Connect to Intiface
        if USING_INTIFACE:
            connector = WebsocketConnector(f"{WEBSOCKET_ADDRESS}:{WEBSOCKET_PORT}", logger=client.logger)
            await client.connect(connector)
            logging.info("Connected to Intiface")

            if client.connected:
                await client.start_scanning()
                scanning = True
                if not CONTINUOUS_SCANNING:
                    await asyncio.sleep(0.2)
                    await client.stop_scanning()
                    scanning = False
                logging.info("Started scanning")

        # Initiate OverStim
        task = asyncio.create_task(self.run_2())
        try:
            await task
        except Exception as e:
            await vibe_manager.stop_all_devices()
            raise e

        # Close program
        await vibe_manager.stop_all_devices()
        if USING_INTIFACE and client.connected:
            if scanning:
                await client.stop_scanning()
            await client.disconnect()
            logging.info("Disconnected.")
        window.close()
        logging.info("Quitting.")

    async def run_2(self) -> None:
        config = self.config
        client = Client("OverStim Ultra", ProtocolSpec.v3)
        vibe_manager = VibeManager()
        player = OverwatchStateTracker()

        # Define constants
        VIBE_FOR_ELIM = config.getboolean("VIBE_FOR_ELIM")
        ELIM_VIBE_INTENSITY = config.getfloat("ELIM_VIBE_INTENSITY")
        ELIM_VIBE_DURATION = config.getfloat("ELIM_VIBE_DURATION")
        VIBE_FOR_ASSIST = config.getboolean("VIBE_FOR_ASSIST")
        ASSIST_VIBE_INTENSITY = config.getfloat("ASSIST_VIBE_INTENSITY")
        ASSIST_VIBE_DURATION = config.getfloat("ASSIST_VIBE_DURATION")
        VIBE_FOR_SAVE = config.getboolean("VIBE_FOR_SAVE")
        SAVE_VIBE_INTENSITY = config.getfloat("SAVE_VIBE_INTENSITY")
        SAVE_VIBE_DURATION = config.getfloat("SAVE_VIBE_DURATION")
        VIBE_FOR_BEING_BEAMED = config.getboolean("VIBE_FOR_BEING_BEAMED")
        VIBE_FOR_BEING_ORBED = config.getboolean("VIBE_FOR_BEING_ORBED")
        HACKED_EVENT = config.getint("HACKED_EVENT")
        HACKED_PATTERN = json.loads(config.get("HACKED_PATTERN"))
        BEING_BEAMED_VIBE_INTENSITY = config.getfloat("BEING_BEAMED_VIBE_INTENSITY")
        BEING_ORBED_VIBE_INTENSITY = config.getfloat("BEING_ORBED_VIBE_INTENSITY")

        # Juno-specific constants
        JUNO_VIBE_FOR_GLIDE_BOOST = config.getboolean("JUNO_VIBE_FOR_GLIDE_BOOST")
        JUNO_GLIDE_BOOST_PATTERN = json.loads(config.get("JUNO_GLIDE_BOOST_PATTERN"))
        JUNO_VIBE_FOR_PULSAR_TORPEDOES = config.getboolean("JUNO_VIBE_FOR_PULSAR_TORPEDOES")
        JUNO_PULSAR_TORPEDOES_PATTERN = json.loads(config.get("JUNO_PULSAR_TORPEDOES_PATTERN"))
        JUNO_PULSAR_TORPEDOES_FIRING_INTENSITY = config.getfloat("JUNO_PULSAR_TORPEDOES_FIRING_INTENSITY")

        # Lucio-specific constants
        LUCIO_VIBE_FOR_HEALING_SONG = config.getboolean("LUCIO_VIBE_FOR_HEALING_SONG")
        LUCIO_HEALING_SONG_PATTERN = json.loads(config.get("LUCIO_HEALING_SONG_PATTERN"))
        LUCIO_VIBE_FOR_SPEED_SONG = config.getboolean("LUCIO_VIBE_FOR_SPEED_SONG")
        LUCIO_SPEED_SONG_PATTERN = json.loads(config.get("LUCIO_SPEED_SONG_PATTERN"))

        # Mercy-specific constants
        MERCY_VIBE_FOR_RESURRECT = config.getboolean("MERCY_VIBE_FOR_RESURRECT")
        MERCY_RESURRECT_VIBE_INTENSITY = config.getfloat("MERCY_RESURRECT_VIBE_INTENSITY")
        MERCY_RESURRECT_VIBE_DURATION = config.getfloat("MERCY_RESURRECT_VIBE_DURATION")
        MERCY_VIBE_FOR_HEAL_BEAM = config.getboolean("MERCY_VIBE_FOR_HEAL_BEAM")
        MERCY_HEAL_BEAM_VIBE_INTENSITY = config.getfloat("MERCY_HEAL_BEAM_VIBE_INTENSITY")
        MERCY_VIBE_FOR_DAMAGE_BEAM = config.getboolean("MERCY_VIBE_FOR_DAMAGE_BEAM")
        MERCY_DAMAGE_BEAM_VIBE_INTENSITY = config.getfloat("MERCY_DAMAGE_BEAM_VIBE_INTENSITY")

        # Zen-specific constants
        ZEN_VIBE_FOR_HARMONY_ORB = config.getboolean("ZEN_VIBE_FOR_HARMONY_ORB")
        ZEN_HARMONY_ORB_VIBE_INTENSITY = config.getfloat("ZEN_HARMONY_ORB_VIBE_INTENSITY")
        ZEN_VIBE_FOR_DISCORD_ORB = config.getboolean("ZEN_VIBE_FOR_DISCORD_ORB")
        ZEN_DISCORD_ORB_VIBE_INTENSITY = config.getfloat("ZEN_DISCORD_ORB_VIBE_INTENSITY")

        # Other constants
        MAX_REFRESH_RATE = config.getint("MAX_REFRESH_RATE")
        DEAD_REFRESH_RATE = config.getfloat("DEAD_REFRESH_RATE")
        LUCIO_CROSSFADE_BUFFER = config.getint("LUCIO_CROSSFADE_BUFFER")
        MERCY_BEAM_DISCONNECT_BUFFER = config.getint("MERCY_BEAM_DISCONNECT_BUFFER")
        ZEN_ORB_DISCONNECT_BUFFER = config.getint("ZEN_ORB_DISCONNECT_BUFFER")

        # Initialize variables
        if window["-PROGRAM_STATUS-"].get() != "INTIFACE ERROR":
            player = OverwatchStateTracker()
            player.supported_heroes["Lucio"].crossfade_buffer_size = LUCIO_CROSSFADE_BUFFER
            player.supported_heroes["Mercy"].beam_disconnect_buffer_size = MERCY_BEAM_DISCONNECT_BUFFER
            player.supported_heroes["Zenyatta"].orb_disconnect_buffer_size = ZEN_ORB_DISCONNECT_BUFFER
        last_refresh = 0
        device_count = 0

        while True:
            # Gives main time to respond to pings from Intiface
            await asyncio.sleep(0)

            if USING_INTIFACE and not client.connected:
                if window["-PROGRAM_STATUS-"].get() != "INTIFACE ERROR":
                    window["Start"].update(disabled=True)
                    window["-PROGRAM_STATUS-"].update("INTIFACE ERROR")
                    logging.info("Lost connection to Intiface. Make sure Intiface Central is started and then restart OverStim.")
                event, values = window.read()
                if event == sg.WIN_CLOSED or event == "Quit":
                    window.close()
                    logging.info("Window closed.")
                    break

            device_count = update_device_count(device_count)

            event, values = window.read(timeout=10)
            if event == sg.WIN_CLOSED or event == "Quit":
                window.close()
                logging.info("Window closed.")
                break

            elif event == "-HERO_SELECTOR-":
                hero_selected = values["-HERO_SELECTOR-"]
                player.switch_hero(hero_selected)
                logging.info(f"Hero switched to {hero_selected}.")

            elif event == "-HERO_AUTO_DETECT-":
                checkbox_state = values["-HERO_AUTO_DETECT-"]
                player.hero_auto_detect = checkbox_state
                window["-HERO_SELECTOR-"].update(disabled=checkbox_state)

            elif event == "Start":
                window["Stop"].update(disabled=False)
                window["Start"].update(disabled=True)
                window["-PROGRAM_STATUS-"].update("RUNNING")
                logging.info("Running...")
                vibe_manager.stopped = False

                player.start_tracking(MAX_REFRESH_RATE)

                counter = 0
                start_time = time.time()

                while True:
                    # Gives main time to respond to pings from Intiface
                    await asyncio.sleep(0)

                    if USING_INTIFACE and not client.connected:
                        break  # TODO: Is this all that needs to be done?

                    counter += 1
                    device_count = update_device_count(device_count)
                    current_time = time.time()
                    await vibe_manager.update(current_time)

                    event, values = window.read(timeout=1)
                    if vibe_manager.stopped:
                        logging.info("Emergency stop detected.")
                        event = "Stop"
                    if event == sg.WIN_CLOSED or event == "Quit":
                        window.close()
                        break
                    elif event == "Stop":
                        await vibe_manager.stop_all_devices()
                        window["-PROGRAM_STATUS-"].update("STOPPING")
                        window["Stop"].update(disabled=True)
                        window["Quit"].update(disabled=True)
                        logging.info("Stopped.")
                        window.refresh()
                        break
                    elif event == "-HERO_SELECTOR-":
                        hero_selected = values["-HERO_SELECTOR-"]
                        player.switch_hero(hero_selected)
                        logging.info(f"Hero switched to {hero_selected}.")
                    elif event == "-HERO_AUTO_DETECT-":
                        checkbox_state = values["-HERO_AUTO_DETECT-"]
                        player.hero_auto_detect = checkbox_state
                        window["-HERO_SELECTOR-"].update(disabled=checkbox_state)

                    if (not player.is_dead) or (
                            player.is_dead and current_time >= last_refresh + (1 / float(DEAD_REFRESH_RATE))):
                        last_refresh = current_time
                        player.refresh()

                        vibe_exists_for_being_hacked = vibe_manager.vibe_exists_for_trigger("hacked")
                        if HACKED_EVENT != 0:
                            if player.hacked and not vibe_exists_for_being_hacked:
                                if HACKED_EVENT == 1:
                                    vibe_manager.clear_vibes()
                                    vibe_manager.add_permanent_vibe(0, "hacked")
                                elif HACKED_EVENT == 2:
                                    vibe_manager.clear_vibes()
                                    vibe_manager.add_permanent_pattern(HACKED_PATTERN, "hacked")
                            elif not player.hacked and vibe_exists_for_being_hacked:
                                vibe_manager.remove_pattern_by_trigger("hacked")

                        if not vibe_exists_for_being_hacked:
                            if VIBE_FOR_ELIM:
                                new_elims = player.new_notifs.get("elimination", 0)
                                if new_elims > 0:
                                    vibe_manager.add_timed_vibe(new_elims * ELIM_VIBE_INTENSITY, "elimination",
                                                                ELIM_VIBE_DURATION)

                            if VIBE_FOR_ASSIST:
                                new_assists = player.new_notifs.get("assist", 0)
                                if new_assists > 0:
                                    vibe_manager.add_timed_vibe(new_assists * ASSIST_VIBE_INTENSITY, "assist",
                                                                ASSIST_VIBE_DURATION)

                            if VIBE_FOR_SAVE:
                                new_saves = player.new_notifs.get("save", 0)
                                if new_saves > 0 and (player.hero.name != "Mercy" or (
                                        player.hero.name == "Mercy" and not player.hero.resurrecting)):
                                    vibe_manager.add_timed_vibe(new_saves * SAVE_VIBE_INTENSITY, "save", SAVE_VIBE_DURATION)

                            if VIBE_FOR_BEING_BEAMED:
                                vibe_manager.toggle_vibe_to_condition("being beamed", BEING_BEAMED_VIBE_INTENSITY,
                                                                      player.being_beamed)

                            if VIBE_FOR_BEING_ORBED:
                                vibe_manager.toggle_vibe_to_condition("being orbed", BEING_ORBED_VIBE_INTENSITY,
                                                                      player.being_orbed)

                            if player.hero.name == "Other":
                                pass

                            elif player.hero.name == "Juno":

                                if JUNO_VIBE_FOR_GLIDE_BOOST:
                                    vibe_manager.toggle_pattern_to_condition("juno glide boost", JUNO_GLIDE_BOOST_PATTERN,
                                                                             player.hero.glide_boost)

                                if JUNO_VIBE_FOR_PULSAR_TORPEDOES:
                                    vibe_manager.toggle_pattern_to_condition("juno pulsar torpedoes",
                                                                             JUNO_PULSAR_TORPEDOES_PATTERN,
                                                                             player.hero.pulsar_torpedoes and not player.hero.pulsar_torpedoes_firing)
                                    vibe_manager.toggle_vibe_to_condition("juno pulsar torpedoes firing",
                                                                          JUNO_PULSAR_TORPEDOES_FIRING_INTENSITY,
                                                                          player.hero.pulsar_torpedoes_firing)

                            elif player.hero.name == "Lucio":

                                if LUCIO_VIBE_FOR_HEALING_SONG:
                                    vibe_manager.toggle_pattern_to_condition("lucio healing song",
                                                                             LUCIO_HEALING_SONG_PATTERN,
                                                                             player.hero.healing_song)

                                if LUCIO_VIBE_FOR_SPEED_SONG:
                                    vibe_manager.toggle_pattern_to_condition("lucio speed song", LUCIO_SPEED_SONG_PATTERN,
                                                                             player.hero.speed_song)

                            elif player.hero.name == "Mercy":

                                if MERCY_VIBE_FOR_RESURRECT:
                                    if player.hero.resurrecting and not vibe_manager.vibe_for_trigger_created_within_seconds(
                                            "mercy resurrect", 3):
                                        vibe_manager.add_timed_vibe(MERCY_RESURRECT_VIBE_INTENSITY, "mercy resurrect",
                                                                    MERCY_RESURRECT_VIBE_DURATION)

                                if MERCY_VIBE_FOR_HEAL_BEAM:
                                    vibe_manager.toggle_vibe_to_condition("mercy heal beam", MERCY_HEAL_BEAM_VIBE_INTENSITY,
                                                                          player.hero.heal_beam)

                                if MERCY_VIBE_FOR_DAMAGE_BEAM:
                                    vibe_manager.toggle_vibe_to_condition("mercy damage beam",
                                                                          MERCY_DAMAGE_BEAM_VIBE_INTENSITY,
                                                                          player.hero.damage_beam)

                            elif player.hero.name == "Zenyatta":

                                if ZEN_VIBE_FOR_HARMONY_ORB:
                                    vibe_manager.toggle_vibe_to_condition("zenyatta harmony orb",
                                                                          ZEN_HARMONY_ORB_VIBE_INTENSITY,
                                                                          player.hero.harmony_orb)

                                if ZEN_VIBE_FOR_DISCORD_ORB:
                                    vibe_manager.toggle_vibe_to_condition("zenyatta discord orb",
                                                                          ZEN_DISCORD_ORB_VIBE_INTENSITY,
                                                                          player.hero.discord_orb)

                        if player.hero_auto_detect and player.detected_hero != player.hero.name:
                            logging.info(f"Hero switch detected: {player.detected_hero}")
                            window["-HERO_SELECTOR-"].update(player.detected_hero)
                            vibe_manager.clear_vibes_matching_regex(f"^{player.hero.name.lower()}")
                            player.switch_hero(player.detected_hero)

                if event == sg.WIN_CLOSED or event == "Quit":
                    logging.info("Window closed.")
                    break

                duration = time.time() - start_time
                logging.info(
                    f"Loops: {counter} | Loops per second: {round(counter / duration, 2)} | Avg. time: {round(1000 * (duration / counter), 2)}ms")
                window.refresh()

                player.stop_tracking()

                window["-PROGRAM_STATUS-"].update("READY")
                window["Quit"].update(disabled=False)
                window["Start"].update(disabled=False)
