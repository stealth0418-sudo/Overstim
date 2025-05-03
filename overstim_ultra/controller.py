#  OverStim Ultra - Controls sex toys based on the game Overwatch 2
#  Copyright (C) 2023-2025 cryo-es
#  Copyright (C) 2024-2025 Pharmercy69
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

import asyncio
import logging
import os
import time

from buttplug import Client, WebsocketConnector, ProtocolSpec, Device

from player_state import PlayerState
from utils import ConfigReader
from vibe import VibeManager


class Controller:
    def __init__(self) -> None:
        self.stop_request = False

        # Prepare resources
        self.config = ConfigReader(os.path.join(os.path.dirname(os.path.dirname(__file__)), "config.ini"))
        self.client = Client("OverStim Ultra", ProtocolSpec.v3)
        self.vibe_manager = VibeManager(self.config)
        self.player_state = PlayerState()

        # Program state
        self.state_program_status = ""
        self.state_hero_selector = ""
        self.state_device_count = ""
        self.state_current_intensity = ""

    async def run(self) -> None:
        # Set up GUI
        logging.info("Ensure you read READ_BEFORE_USING.txt before using this program.")

        # Connect to Intiface
        scanning = False
        if self.config.USING_INTIFACE:
            connector = WebsocketConnector(f"{self.config.WEBSOCKET_ADDRESS}:{self.config.WEBSOCKET_PORT}",
                                           logger=self.client.logger)
            await self.client.connect(connector)
            logging.info("Connected to Intiface")

            if self.client.connected:
                await self.client.start_scanning()
                scanning = True
                if not self.config.CONTINUOUS_SCANNING:
                    await asyncio.sleep(0.2)
                    await self.client.stop_scanning()
                    scanning = False
                logging.info("Started scanning")

        # Initiate OverStim
        try:
            await self.run_2()
        finally:
            await self.vibe_manager.stop_all_devices(self.get_devices())
            self.state_current_intensity = "0%"
            if self.config.USING_INTIFACE and self.client.connected:
                if scanning:
                    await self.client.stop_scanning()
                await self.client.disconnect()
                logging.info("Disconnected.")

    async def run_2(self) -> None:
        # Initialize variables
        if self.state_program_status != "INTIFACE ERROR":
            self.player_state = PlayerState()  # FIXME: initialized twice
            self.player_state.supported_heroes["Lucio"].crossfade_buffer_size = self.config.LUCIO_CROSSFADE_BUFFER
            self.player_state.supported_heroes["Mercy"].beam_disconnect_buffer_size = \
                self.config.MERCY_BEAM_DISCONNECT_BUFFER
            self.player_state.supported_heroes["Zenyatta"].orb_disconnect_buffer_size = \
                self.config.ZEN_ORB_DISCONNECT_BUFFER
        last_refresh = 0
        device_count = 0

        while True:
            # Gives main time to respond to pings from Intiface
            await asyncio.sleep(0)

            if self.config.USING_INTIFACE and not self.client.connected:
                if self.state_program_status != "INTIFACE ERROR":
                    self.state_program_status = "INTIFACE ERROR"
                    logging.info("Lost connection to Intiface. "
                                 "Make sure Intiface Central is started and then restart OverStim.")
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
                self.player_state.switch_hero(hero_selected)
                logging.info(f"Hero switched to {hero_selected}.")

            elif event == "-HERO_AUTO_DETECT-":
                checkbox_state = values["-HERO_AUTO_DETECT-"]
                self.player_state.hero_auto_detect = checkbox_state
                self.state_hero_selector.update(disabled=checkbox_state)

            elif event == "Start":
                self.state_program_status = "RUNNING"
                logging.info("Running...")
                self.vibe_manager.stopped = False

                self.player_state.start_tracking(self.config.MAX_REFRESH_RATE)

                counter = 0
                start_time = time.time()

                while True:
                    # Gives main time to respond to pings from Intiface
                    await asyncio.sleep(0)

                    if self.config.USING_INTIFACE and not self.client.connected:
                        break  # TODO: Is this all that needs to be done?

                    counter += 1
                    device_count = self.update_device_count(device_count)
                    current_time = time.time()
                    await self.vibe_manager.update(self.get_devices(), current_time)
                    self.state_current_intensity = (
                            str(int(self.vibe_manager.current_intensity * 100)) +
                            ("%" if self.vibe_manager.current_intensity == self.vibe_manager.real_intensity else
                             f"% (max {int(self.config.MAX_VIBE_INTENSITY * 100)}%)"))

                    event, values = window.read(timeout=1)
                    if self.vibe_manager.stopped:
                        logging.info("Emergency stop detected.")
                        event = "Stop"
                    if event == sg.WIN_CLOSED or event == "Quit":
                        window.close()
                        break
                    elif event == "Stop":
                        await self.vibe_manager.stop_all_devices(self.get_devices())
                        self.state_current_intensity = "0%"
                        self.state_program_status = "STOPPING"
                        logging.info("Stopped.")
                        window.refresh()
                        break
                    elif event == "-HERO_SELECTOR-":
                        hero_selected = values["-HERO_SELECTOR-"]
                        self.player_state.switch_hero(hero_selected)
                        logging.info(f"Hero switched to {hero_selected}.")
                    elif event == "-HERO_AUTO_DETECT-":
                        checkbox_state = values["-HERO_AUTO_DETECT-"]
                        self.player_state.hero_auto_detect = checkbox_state
                        self.state_hero_selector.update(disabled=checkbox_state)

                    if not self.player_state.is_dead or (
                            self.player_state.is_dead and
                            current_time >= last_refresh + (1 / float(self.config.DEAD_REFRESH_RATE))):
                        last_refresh = current_time
                        self.player_state.refresh()

                        vibe_exists_for_being_hacked = self.vibe_manager.vibe_exists_for_trigger("hacked")
                        if self.config.HACKED_EVENT != 0:
                            if self.player_state.hacked and not vibe_exists_for_being_hacked:
                                if self.config.HACKED_EVENT == 1:
                                    self.vibe_manager.clear_vibes()
                                    self.vibe_manager.add_permanent_vibe(0, "hacked")
                                elif self.config.HACKED_EVENT == 2:
                                    self.vibe_manager.clear_vibes()
                                    self.vibe_manager.add_permanent_pattern(self.config.HACKED_PATTERN, "hacked")
                            elif not self.player_state.hacked and vibe_exists_for_being_hacked:
                                self.vibe_manager.remove_pattern_by_trigger("hacked")

                        if not vibe_exists_for_being_hacked:
                            if self.config.VIBE_FOR_ELIM:
                                new_elims = self.player_state.new_notifs.get("elimination", 0)
                                if new_elims > 0:
                                    self.vibe_manager.add_timed_vibe(
                                        new_elims * self.config.ELIM_VIBE_INTENSITY, "elimination",
                                        self.config.ELIM_VIBE_DURATION)

                            if self.config.VIBE_FOR_ASSIST:
                                new_assists = self.player_state.new_notifs.get("assist", 0)
                                if new_assists > 0:
                                    self.vibe_manager.add_timed_vibe(
                                        new_assists * self.config.ASSIST_VIBE_INTENSITY, "assist",
                                        self.config.ASSIST_VIBE_DURATION)

                            if self.config.VIBE_FOR_SAVE:
                                new_saves = self.player_state.new_notifs.get("save", 0)
                                if new_saves > 0 and (self.player_state.hero.name != "Mercy" or (
                                        self.player_state.hero.name == "Mercy" and
                                        not self.player_state.hero.resurrecting)):
                                    self.vibe_manager.add_timed_vibe(
                                        new_saves * self.config.SAVE_VIBE_INTENSITY, "save",
                                        self.config.SAVE_VIBE_DURATION)

                            if self.config.VIBE_FOR_BEING_BEAMED:
                                self.vibe_manager.toggle_vibe_to_condition(
                                    "being beamed", self.config.BEING_BEAMED_VIBE_INTENSITY,
                                    self.player_state.being_beamed)

                            if self.config.VIBE_FOR_BEING_ORBED:
                                self.vibe_manager.toggle_vibe_to_condition(
                                    "being orbed", self.config.BEING_ORBED_VIBE_INTENSITY,
                                    self.player_state.being_orbed)

                            if self.player_state.hero.name == "Other":
                                pass

                            elif self.player_state.hero.name == "Juno":

                                if self.config.JUNO_VIBE_FOR_GLIDE_BOOST:
                                    self.vibe_manager.toggle_pattern_to_condition(
                                        "juno glide boost", self.config.JUNO_GLIDE_BOOST_PATTERN,
                                        self.player_state.hero.glide_boost)

                                if self.config.JUNO_VIBE_FOR_PULSAR_TORPEDOES:
                                    self.vibe_manager.toggle_pattern_to_condition(
                                        "juno pulsar torpedoes", self.config.JUNO_PULSAR_TORPEDOES_PATTERN,
                                        self.player_state.hero.pulsar_torpedoes and
                                        not self.player_state.hero.pulsar_torpedoes_firing)
                                    self.vibe_manager.toggle_vibe_to_condition(
                                        "juno pulsar torpedoes firing",
                                        self.config.JUNO_PULSAR_TORPEDOES_FIRING_INTENSITY,
                                        self.player_state.hero.pulsar_torpedoes_firing)

                            elif self.player_state.hero.name == "Lucio":

                                if self.config.LUCIO_VIBE_FOR_HEALING_SONG:
                                    self.vibe_manager.toggle_pattern_to_condition(
                                        "lucio healing song", self.config.LUCIO_HEALING_SONG_PATTERN,
                                        self.player_state.hero.healing_song)

                                if self.config.LUCIO_VIBE_FOR_SPEED_SONG:
                                    self.vibe_manager.toggle_pattern_to_condition(
                                        "lucio speed song", self.config.LUCIO_SPEED_SONG_PATTERN,
                                        self.player_state.hero.speed_song)

                            elif self.player_state.hero.name == "Mercy":

                                if self.config.MERCY_VIBE_FOR_RESURRECT:
                                    if self.player_state.hero.resurrecting and \
                                            not self.vibe_manager.vibe_for_trigger_created_within_seconds(
                                                "mercy resurrect", 3):
                                        self.vibe_manager.add_timed_vibe(
                                            self.config.MERCY_RESURRECT_VIBE_INTENSITY, "mercy resurrect",
                                            self.config.MERCY_RESURRECT_VIBE_DURATION)

                                if self.config.MERCY_VIBE_FOR_HEAL_BEAM:
                                    self.vibe_manager.toggle_vibe_to_condition(
                                        "mercy heal beam", self.config.MERCY_HEAL_BEAM_VIBE_INTENSITY,
                                        self.player_state.hero.heal_beam)

                                if self.config.MERCY_VIBE_FOR_DAMAGE_BEAM:
                                    self.vibe_manager.toggle_vibe_to_condition(
                                        "mercy damage beam", self.config.MERCY_DAMAGE_BEAM_VIBE_INTENSITY,
                                        self.player_state.hero.damage_beam)

                            elif self.player_state.hero.name == "Zenyatta":

                                if self.config.ZEN_VIBE_FOR_HARMONY_ORB:
                                    self.vibe_manager.toggle_vibe_to_condition(
                                        "zenyatta harmony orb", self.config.ZEN_HARMONY_ORB_VIBE_INTENSITY,
                                        self.player_state.hero.harmony_orb)

                                if self.config.ZEN_VIBE_FOR_DISCORD_ORB:
                                    self.vibe_manager.toggle_vibe_to_condition(
                                        "zenyatta discord orb", self.config.ZEN_DISCORD_ORB_VIBE_INTENSITY,
                                        self.player_state.hero.discord_orb)

                        if self.player_state.hero_auto_detect and \
                                self.player_state.detected_hero != self.player_state.hero.name:
                            logging.info(f"Hero switch detected: {self.player_state.detected_hero}")
                            self.state_hero_selector = self.player_state.detected_hero
                            self.vibe_manager.clear_vibes_matching_regex(f"^{self.player_state.hero.name.lower()}")
                            self.player_state.switch_hero(self.player_state.detected_hero)

                if event == sg.WIN_CLOSED or event == "Quit":
                    logging.info("Window closed.")
                    break

                duration = time.time() - start_time
                logging.info(
                    f"Loops: {counter} | "
                    f"Loops per second: {round(counter / duration, 2)} | "
                    f"Avg. time: {round(1000 * (duration / counter), 2)}ms")
                window.refresh()

                self.player_state.stop_tracking()

                self.state_program_status = "READY"

    def get_devices(self) -> list[Device]:
        return [device for device in self.client.devices.values()
                if device.name not in self.config.EXCLUDED_DEVICE_NAMES]

    def update_device_count(self, last_device_count: int) -> int:
        current_device_count = len(self.get_devices())
        if current_device_count != last_device_count:
            self.state_device_count = str(current_device_count)
        return current_device_count
