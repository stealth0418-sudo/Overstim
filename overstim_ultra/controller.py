#  OverStim Ultra - Controls sex toys based on the game Overwatch 2
#  Copyright (C) 2023-2025 cryo-es (also known as Xylopolis)
#  Copyright (C) 2024-2025 Pharmercy (also known as Pharmercy69)
#
#  This program is free software: you can redistribute it and/or modify
#  it under the terms of the GNU Affero General Public License as
#  published by the Free Software Foundation, either version 3 of the
#  License, or (at your option) any later version.
#
#  This program is distributed in the hope that it will be useful,
#  but WITHOUT ANY WARRANTY; without even the implied warranty of
#  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#  GNU Affero General Public License for more details.
#
#  You should have received a copy of the GNU Affero General Public License
#  along with this program.  If not, see <https://www.gnu.org/licenses/>.

import configparser
import logging
import asyncio
import json
import time
import os

from buttplug import Client, WebsocketConnector, ProtocolSpec, Device

from owstate import OverwatchStateTracker
from vibe import VibeManager


class Controller:
    def __init__(self) -> None:
        self.stop_request = False

        # Prepare resources
        self.client = Client("OverStim Ultra", ProtocolSpec.v3)
        self.vibe_manager = VibeManager()
        self.player = OverwatchStateTracker()
        config_parser = configparser.ConfigParser()
        config_parser.read(os.path.join(os.path.dirname(os.path.dirname(__file__)), "config.ini"))
        self.config = config_parser["OverStim"]

    async def run(self) -> None:
        # Define global constants
        USING_INTIFACE = self.config.getboolean("USING_INTIFACE")
        MAX_VIBE_INTENSITY = self.clamp_value(self.config.getfloat("MAX_VIBE_INTENSITY"), 1, value_name="MAX_VIBE_INTENSITY")
        SCALE_ALL_INTENSITIES_BY_MAX_INTENSITY = self.config.getboolean("SCALE_ALL_INTENSITIES_BY_MAX_INTENSITY")
        EXCLUDED_DEVICE_NAMES = json.loads(self.config.get("EXCLUDED_DEVICE_NAMES"))

        # Define constants
        CONTINUOUS_SCANNING = self.config.getboolean("CONTINUOUS_SCANNING")
        WEBSOCKET_ADDRESS = self.config["WEBSOCKET_ADDRESS"]
        WEBSOCKET_PORT = self.config["WEBSOCKET_PORT"]

        # Set up GUI
        logging.info("Ensure you read READ_BEFORE_USING.txt before using this program.")

        # Connect to Intiface
        scanning = False
        if USING_INTIFACE:
            connector = WebsocketConnector(f"{WEBSOCKET_ADDRESS}:{WEBSOCKET_PORT}", logger=self.client.logger)
            await self.client.connect(connector)
            logging.info("Connected to Intiface")

            if self.client.connected:
                await self.client.start_scanning()
                scanning = True
                if not CONTINUOUS_SCANNING:
                    await asyncio.sleep(0.2)
                    await self.client.stop_scanning()
                    scanning = False
                logging.info("Started scanning")

        # Initiate OverStim
        try:
            await self.run_2()
        finally:
            await self.vibe_manager.stop_all_devices()
            if USING_INTIFACE and self.client.connected:
                if scanning:
                    await self.client.stop_scanning()
                await self.client.disconnect()
                logging.info("Disconnected.")

    async def run_2(self) -> None:
        # Define constants
        VIBE_FOR_ELIM = self.config.getboolean("VIBE_FOR_ELIM")
        ELIM_VIBE_INTENSITY = self.config.getfloat("ELIM_VIBE_INTENSITY")
        ELIM_VIBE_DURATION = self.config.getfloat("ELIM_VIBE_DURATION")
        VIBE_FOR_ASSIST = self.config.getboolean("VIBE_FOR_ASSIST")
        ASSIST_VIBE_INTENSITY = self.config.getfloat("ASSIST_VIBE_INTENSITY")
        ASSIST_VIBE_DURATION = self.config.getfloat("ASSIST_VIBE_DURATION")
        VIBE_FOR_SAVE = self.config.getboolean("VIBE_FOR_SAVE")
        SAVE_VIBE_INTENSITY = self.config.getfloat("SAVE_VIBE_INTENSITY")
        SAVE_VIBE_DURATION = self.config.getfloat("SAVE_VIBE_DURATION")
        VIBE_FOR_BEING_BEAMED = self.config.getboolean("VIBE_FOR_BEING_BEAMED")
        VIBE_FOR_BEING_ORBED = self.config.getboolean("VIBE_FOR_BEING_ORBED")
        HACKED_EVENT = self.config.getint("HACKED_EVENT")
        HACKED_PATTERN = json.loads(self.config.get("HACKED_PATTERN"))
        BEING_BEAMED_VIBE_INTENSITY = self.config.getfloat("BEING_BEAMED_VIBE_INTENSITY")
        BEING_ORBED_VIBE_INTENSITY = self.config.getfloat("BEING_ORBED_VIBE_INTENSITY")

        # Juno-specific constants
        JUNO_VIBE_FOR_GLIDE_BOOST = self.config.getboolean("JUNO_VIBE_FOR_GLIDE_BOOST")
        JUNO_GLIDE_BOOST_PATTERN = json.loads(self.config.get("JUNO_GLIDE_BOOST_PATTERN"))
        JUNO_VIBE_FOR_PULSAR_TORPEDOES = self.config.getboolean("JUNO_VIBE_FOR_PULSAR_TORPEDOES")
        JUNO_PULSAR_TORPEDOES_PATTERN = json.loads(self.config.get("JUNO_PULSAR_TORPEDOES_PATTERN"))
        JUNO_PULSAR_TORPEDOES_FIRING_INTENSITY = self.config.getfloat("JUNO_PULSAR_TORPEDOES_FIRING_INTENSITY")

        # Lucio-specific constants
        LUCIO_VIBE_FOR_HEALING_SONG = self.config.getboolean("LUCIO_VIBE_FOR_HEALING_SONG")
        LUCIO_HEALING_SONG_PATTERN = json.loads(self.config.get("LUCIO_HEALING_SONG_PATTERN"))
        LUCIO_VIBE_FOR_SPEED_SONG = self.config.getboolean("LUCIO_VIBE_FOR_SPEED_SONG")
        LUCIO_SPEED_SONG_PATTERN = json.loads(self.config.get("LUCIO_SPEED_SONG_PATTERN"))

        # Mercy-specific constants
        MERCY_VIBE_FOR_RESURRECT = self.config.getboolean("MERCY_VIBE_FOR_RESURRECT")
        MERCY_RESURRECT_VIBE_INTENSITY = self.config.getfloat("MERCY_RESURRECT_VIBE_INTENSITY")
        MERCY_RESURRECT_VIBE_DURATION = self.config.getfloat("MERCY_RESURRECT_VIBE_DURATION")
        MERCY_VIBE_FOR_HEAL_BEAM = self.config.getboolean("MERCY_VIBE_FOR_HEAL_BEAM")
        MERCY_HEAL_BEAM_VIBE_INTENSITY = self.config.getfloat("MERCY_HEAL_BEAM_VIBE_INTENSITY")
        MERCY_VIBE_FOR_DAMAGE_BEAM = self.config.getboolean("MERCY_VIBE_FOR_DAMAGE_BEAM")
        MERCY_DAMAGE_BEAM_VIBE_INTENSITY = self.config.getfloat("MERCY_DAMAGE_BEAM_VIBE_INTENSITY")

        # Zen-specific constants
        ZEN_VIBE_FOR_HARMONY_ORB = self.config.getboolean("ZEN_VIBE_FOR_HARMONY_ORB")
        ZEN_HARMONY_ORB_VIBE_INTENSITY = self.config.getfloat("ZEN_HARMONY_ORB_VIBE_INTENSITY")
        ZEN_VIBE_FOR_DISCORD_ORB = self.config.getboolean("ZEN_VIBE_FOR_DISCORD_ORB")
        ZEN_DISCORD_ORB_VIBE_INTENSITY = self.config.getfloat("ZEN_DISCORD_ORB_VIBE_INTENSITY")

        # Other constants
        MAX_REFRESH_RATE = self.config.getint("MAX_REFRESH_RATE")
        DEAD_REFRESH_RATE = self.config.getfloat("DEAD_REFRESH_RATE")
        LUCIO_CROSSFADE_BUFFER = self.config.getint("LUCIO_CROSSFADE_BUFFER")
        MERCY_BEAM_DISCONNECT_BUFFER = self.config.getint("MERCY_BEAM_DISCONNECT_BUFFER")
        ZEN_ORB_DISCONNECT_BUFFER = self.config.getint("ZEN_ORB_DISCONNECT_BUFFER")

        # Initialize variables
        if window["-PROGRAM_STATUS-"].get() != "INTIFACE ERROR":
            self.player = OverwatchStateTracker()
            self.player.supported_heroes["Lucio"].crossfade_buffer_size = LUCIO_CROSSFADE_BUFFER
            self.player.supported_heroes["Mercy"].beam_disconnect_buffer_size = MERCY_BEAM_DISCONNECT_BUFFER
            self.player.supported_heroes["Zenyatta"].orb_disconnect_buffer_size = ZEN_ORB_DISCONNECT_BUFFER
        last_refresh = 0
        device_count = 0

        while True:
            # Gives main time to respond to pings from Intiface
            await asyncio.sleep(0)

            if USING_INTIFACE and not self.client.connected:
                if window["-PROGRAM_STATUS-"].get() != "INTIFACE ERROR":
                    window["Start"].update(disabled=True)
                    window["-PROGRAM_STATUS-"].update("INTIFACE ERROR")
                    logging.info("Lost connection to Intiface. Make sure Intiface Central is started and then restart OverStim.")
                event, values = window.read()
                if event == sg.WIN_CLOSED or event == "Quit":
                    window.close()
                    logging.info("Window closed.")
                    break

            device_count = self.update_device_count(device_count)

            event, values = window.read(timeout=10)
            if event == sg.WIN_CLOSED or event == "Quit":
                window.close()
                logging.info("Window closed.")
                break

            elif event == "-HERO_SELECTOR-":
                hero_selected = values["-HERO_SELECTOR-"]
                self.player.switch_hero(hero_selected)
                logging.info(f"Hero switched to {hero_selected}.")

            elif event == "-HERO_AUTO_DETECT-":
                checkbox_state = values["-HERO_AUTO_DETECT-"]
                self.player.hero_auto_detect = checkbox_state
                window["-HERO_SELECTOR-"].update(disabled=checkbox_state)

            elif event == "Start":
                window["Stop"].update(disabled=False)
                window["Start"].update(disabled=True)
                window["-PROGRAM_STATUS-"].update("RUNNING")
                logging.info("Running...")
                self.vibe_manager.stopped = False

                self.player.start_tracking(MAX_REFRESH_RATE)

                counter = 0
                start_time = time.time()

                while True:
                    # Gives main time to respond to pings from Intiface
                    await asyncio.sleep(0)

                    if USING_INTIFACE and not self.client.connected:
                        break  # TODO: Is this all that needs to be done?

                    counter += 1
                    device_count = self.update_device_count(device_count)
                    current_time = time.time()
                    await self.vibe_manager.update(current_time)

                    event, values = window.read(timeout=1)
                    if self.vibe_manager.stopped:
                        logging.info("Emergency stop detected.")
                        event = "Stop"
                    if event == sg.WIN_CLOSED or event == "Quit":
                        window.close()
                        break
                    elif event == "Stop":
                        await self.vibe_manager.stop_all_devices()
                        window["-PROGRAM_STATUS-"].update("STOPPING")
                        window["Stop"].update(disabled=True)
                        window["Quit"].update(disabled=True)
                        logging.info("Stopped.")
                        window.refresh()
                        break
                    elif event == "-HERO_SELECTOR-":
                        hero_selected = values["-HERO_SELECTOR-"]
                        self.player.switch_hero(hero_selected)
                        logging.info(f"Hero switched to {hero_selected}.")
                    elif event == "-HERO_AUTO_DETECT-":
                        checkbox_state = values["-HERO_AUTO_DETECT-"]
                        self.player.hero_auto_detect = checkbox_state
                        window["-HERO_SELECTOR-"].update(disabled=checkbox_state)

                    if (not self.player.is_dead) or (
                            self.player.is_dead and current_time >= last_refresh + (1 / float(DEAD_REFRESH_RATE))):
                        last_refresh = current_time
                        self.player.refresh()

                        vibe_exists_for_being_hacked = self.vibe_manager.vibe_exists_for_trigger("hacked")
                        if HACKED_EVENT != 0:
                            if self.player.hacked and not vibe_exists_for_being_hacked:
                                if HACKED_EVENT == 1:
                                    self.vibe_manager.clear_vibes()
                                    self.vibe_manager.add_permanent_vibe(0, "hacked")
                                elif HACKED_EVENT == 2:
                                    self.vibe_manager.clear_vibes()
                                    self.vibe_manager.add_permanent_pattern(HACKED_PATTERN, "hacked")
                            elif not self.player.hacked and vibe_exists_for_being_hacked:
                                self.vibe_manager.remove_pattern_by_trigger("hacked")

                        if not vibe_exists_for_being_hacked:
                            if VIBE_FOR_ELIM:
                                new_elims = self.player.new_notifs.get("elimination", 0)
                                if new_elims > 0:
                                    self.vibe_manager.add_timed_vibe(new_elims * ELIM_VIBE_INTENSITY, "elimination",
                                                                ELIM_VIBE_DURATION)

                            if VIBE_FOR_ASSIST:
                                new_assists = self.player.new_notifs.get("assist", 0)
                                if new_assists > 0:
                                    self.vibe_manager.add_timed_vibe(new_assists * ASSIST_VIBE_INTENSITY, "assist",
                                                                ASSIST_VIBE_DURATION)

                            if VIBE_FOR_SAVE:
                                new_saves = self.player.new_notifs.get("save", 0)
                                if new_saves > 0 and (self.player.hero.name != "Mercy" or (
                                        self.player.hero.name == "Mercy" and not self.player.hero.resurrecting)):
                                    self.vibe_manager.add_timed_vibe(new_saves * SAVE_VIBE_INTENSITY, "save", SAVE_VIBE_DURATION)

                            if VIBE_FOR_BEING_BEAMED:
                                self.vibe_manager.toggle_vibe_to_condition("being beamed", BEING_BEAMED_VIBE_INTENSITY,
                                                                      self.player.being_beamed)

                            if VIBE_FOR_BEING_ORBED:
                                self.vibe_manager.toggle_vibe_to_condition("being orbed", BEING_ORBED_VIBE_INTENSITY,
                                                                      self.player.being_orbed)

                            if self.player.hero.name == "Other":
                                pass

                            elif self.player.hero.name == "Juno":

                                if JUNO_VIBE_FOR_GLIDE_BOOST:
                                    self.vibe_manager.toggle_pattern_to_condition("juno glide boost", JUNO_GLIDE_BOOST_PATTERN,
                                                                             self.player.hero.glide_boost)

                                if JUNO_VIBE_FOR_PULSAR_TORPEDOES:
                                    self.vibe_manager.toggle_pattern_to_condition("juno pulsar torpedoes",
                                                                             JUNO_PULSAR_TORPEDOES_PATTERN,
                                                                             self.player.hero.pulsar_torpedoes and not self.player.hero.pulsar_torpedoes_firing)
                                    self.vibe_manager.toggle_vibe_to_condition("juno pulsar torpedoes firing",
                                                                          JUNO_PULSAR_TORPEDOES_FIRING_INTENSITY,
                                                                          self.player.hero.pulsar_torpedoes_firing)

                            elif self.player.hero.name == "Lucio":

                                if LUCIO_VIBE_FOR_HEALING_SONG:
                                    self.vibe_manager.toggle_pattern_to_condition("lucio healing song",
                                                                             LUCIO_HEALING_SONG_PATTERN,
                                                                             self.player.hero.healing_song)

                                if LUCIO_VIBE_FOR_SPEED_SONG:
                                    self.vibe_manager.toggle_pattern_to_condition("lucio speed song", LUCIO_SPEED_SONG_PATTERN,
                                                                             self.player.hero.speed_song)

                            elif self.player.hero.name == "Mercy":

                                if MERCY_VIBE_FOR_RESURRECT:
                                    if self.player.hero.resurrecting and not self.vibe_manager.vibe_for_trigger_created_within_seconds(
                                            "mercy resurrect", 3):
                                        self.vibe_manager.add_timed_vibe(MERCY_RESURRECT_VIBE_INTENSITY, "mercy resurrect",
                                                                    MERCY_RESURRECT_VIBE_DURATION)

                                if MERCY_VIBE_FOR_HEAL_BEAM:
                                    self.vibe_manager.toggle_vibe_to_condition("mercy heal beam", MERCY_HEAL_BEAM_VIBE_INTENSITY,
                                                                          self.player.hero.heal_beam)

                                if MERCY_VIBE_FOR_DAMAGE_BEAM:
                                    self.vibe_manager.toggle_vibe_to_condition("mercy damage beam",
                                                                          MERCY_DAMAGE_BEAM_VIBE_INTENSITY,
                                                                          self.player.hero.damage_beam)

                            elif self.player.hero.name == "Zenyatta":

                                if ZEN_VIBE_FOR_HARMONY_ORB:
                                    self.vibe_manager.toggle_vibe_to_condition("zenyatta harmony orb",
                                                                          ZEN_HARMONY_ORB_VIBE_INTENSITY,
                                                                          self.player.hero.harmony_orb)

                                if ZEN_VIBE_FOR_DISCORD_ORB:
                                    self.vibe_manager.toggle_vibe_to_condition("zenyatta discord orb",
                                                                          ZEN_DISCORD_ORB_VIBE_INTENSITY,
                                                                          self.player.hero.discord_orb)

                        if self.player.hero_auto_detect and self.player.detected_hero != self.player.hero.name:
                            logging.info(f"Hero switch detected: {self.player.detected_hero}")
                            window["-HERO_SELECTOR-"].update(self.player.detected_hero)
                            self.vibe_manager.clear_vibes_matching_regex(f"^{self.player.hero.name.lower()}")
                            self.player.switch_hero(self.player.detected_hero)

                if event == sg.WIN_CLOSED or event == "Quit":
                    logging.info("Window closed.")
                    break

                duration = time.time() - start_time
                logging.info(
                    f"Loops: {counter} | Loops per second: {round(counter / duration, 2)} | Avg. time: {round(1000 * (duration / counter), 2)}ms")
                window.refresh()

                self.player.stop_tracking()

                window["-PROGRAM_STATUS-"].update("READY")
                window["Quit"].update(disabled=False)
                window["Start"].update(disabled=False)

    @staticmethod
    def clamp_value(value: float, max_value: float, min_value: float = 0, value_name: str = "value") -> float:
        if value > max_value:
            value = max_value
        elif value < min_value:
            logging.info(
                f"Tried to set {value_name} to {value} but it cannot be lower than {min_value}. Setting it to {min_value}.")
            value = min_value
        return value

    @staticmethod
    def round_value_to_nearest_step(value: float, step: float) -> float:
        digits_to_round_to = len(str(float(step)).split(".")[1])
        return round(step * round(value / step, 0), digits_to_round_to)

    def get_devices(self) -> list[Device]:
        return [device for device in self.client.devices.values() if device.name not in EXCLUDED_DEVICE_NAMES]

    def update_device_count(self, last_device_count: int) -> int:
        current_device_count = len(self.get_devices())
        if current_device_count != last_device_count:
            window["-DEVICE_COUNT-"].update(current_device_count)
        return current_device_count
