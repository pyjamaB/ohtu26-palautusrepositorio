from web_app import create_app


class FlaskRobotLibrary:
    ROBOT_LIBRARY_SCOPE = "TEST SUITE"

    def __init__(self):
        self.app = create_app("robot-framework-test-key")
        self.app.config["TESTING"] = True
        self.clients = {}
        self.last_responses = {}
        self.active_browser = None

    def new_browser_session(self):
        browser_id = f"browser-{len(self.clients) + 1}"
        self.clients[browser_id] = self.app.test_client()
        self.active_browser = browser_id
        return browser_id

    def switch_browser_session(self, browser_id):
        if browser_id not in self.clients:
            raise AssertionError(f"Tuntematon selainistunto: {browser_id}")
        self.active_browser = browser_id

    def open_home_page(self):
        return self._send(self._client().get("/"))

    def start_game(self, game_mode):
        return self._send(
            self._client().post(
                "/aloita",
                data={"pelimuoto": game_mode},
                follow_redirects=True,
            )
        )

    def play_round(self, first_move, second_move=None):
        form_data = {"eka_siirto": first_move}
        if second_move is not None:
            form_data["toka_siirto"] = second_move
        return self._send(
            self._client().post("/kierros", data=form_data, follow_redirects=True)
        )

    def reset_game(self):
        return self._send(self._client().post("/nollaa", follow_redirects=True))

    def last_response_status(self):
        return self.last_responses[self.active_browser].status_code

    def _client(self):
        if self.active_browser is None:
            self.new_browser_session()
        return self.clients[self.active_browser]

    def _send(self, response):
        self.last_responses[self.active_browser] = response
        return response.get_data(as_text=True)