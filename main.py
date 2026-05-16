import os
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs
import json
import services


class MyHandler(BaseHTTPRequestHandler):
    def handle_one_request(self):
        try:
            super().handle_one_request()
        except services.NotFoundException:
            raise  # не трогаем
        except services.ConflictException:
            raise  # не трогаем
        except services.BadRequestException:
            raise  # не трогаем
        except Exception:
            self.send_response(500)
            self._send_cors_headers()
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(
                json.dumps({"message": "Внутренняя ошибка сервера"}).encode("utf-8")
            )

    def _get_required_field(self, form_data, field_name):
        if field_name not in form_data or form_data[field_name][0] == "":
            raise services.BadRequestException("Отсутствует нужное поле формы")
        return form_data[field_name][0]

    def _send_cors_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PATCH, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def do_OPTIONS(self):
        self.send_response(204)
        self._send_cors_headers()
        self.end_headers()

    def do_GET(self):
        if self.path == "/currencies":
            currencies = services.get_all_currencies()
            json_data = json.dumps(currencies)
            self.send_response(200)
            self._send_cors_headers()
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json_data.encode("utf-8"))

        elif self.path.startswith("/currency/"):
            try:
                currency = services.get_currency(self.path[len("/currency/") :])
                json_data = json.dumps(currency)
                self.send_response(200)
                self._send_cors_headers()
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json_data.encode("utf-8"))
            except services.NotFoundException as e:
                self.send_response(404)
                self._send_cors_headers()
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"message": str(e)}).encode("utf-8"))

        elif self.path.startswith("/exchangeRates"):
            exchange_rates = services.get_all_exchange_rates()
            rates = []
            for row in exchange_rates:
                rates.append(services.format_exchange_rate(row))
            json_data = json.dumps(rates)
            self.send_response(200)
            self._send_cors_headers()
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json_data.encode("utf-8"))

        elif self.path.startswith("/exchangeRate/"):
            base_code, target_code = (
                self.path.split("/")[-1][:3],
                self.path.split("/")[-1][3:],
            )
            try:
                rate = services.get_exchange_rate(base_code, target_code)
                result = services.format_exchange_rate(rate)
                json_data = json.dumps(result)
                self.send_response(200)
                self._send_cors_headers()
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json_data.encode("utf-8"))
            except services.NotFoundException as e:
                self.send_response(404)
                self._send_cors_headers()
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"message": str(e)}).encode("utf-8"))

        elif self.path.startswith("/exchange"):
            try:
                if "?" not in self.path:
                    raise services.BadRequestException("Отсутствует нужное поле формы")
                params = parse_qs(self.path.split("?")[1])
                from_code = self._get_required_field(params, "from")
                to_code = self._get_required_field(params, "to")
                amount = self._get_required_field(params, "amount")
                result = services.calculate_exchange(from_code, to_code, amount)
                json_data = json.dumps(result)
                self.send_response(200)
                self._send_cors_headers()
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json_data.encode("utf-8"))
            except services.BadRequestException as e:
                self.send_response(400)
                self._send_cors_headers()
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"message": str(e)}).encode("utf-8"))
            except services.NotFoundException as e:
                self.send_response(404)
                self._send_cors_headers()
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"message": str(e)}).encode("utf-8"))

    def do_POST(self):
        if self.path == "/currencies":
            content_length = int(self.headers["Content-Length"])
            post_data = self.rfile.read(content_length)
            form_data = parse_qs(post_data.decode("utf-8"))
            try:
                name = self._get_required_field(form_data, "name")
                code = self._get_required_field(form_data, "code")
                sign = self._get_required_field(form_data, "sign")
                result = services.create_currency(name, code, sign)
                self.send_response(201)
                self._send_cors_headers()
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps(result).encode("utf-8"))
            except services.ConflictException as e:
                self.send_response(409)
                self._send_cors_headers()
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"message": str(e)}).encode("utf-8"))
            except services.BadRequestException as e:
                self.send_response(400)
                self._send_cors_headers()
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"message": str(e)}).encode("utf-8"))

        elif self.path == "/exchangeRates":
            content_length = int(self.headers["Content-Length"])
            post_data = self.rfile.read(content_length)
            form_data = parse_qs(post_data.decode("utf-8"))
            try:
                base_currency_code = self._get_required_field(
                    form_data, "baseCurrencyCode"
                )
                target_currency_code = self._get_required_field(
                    form_data, "targetCurrencyCode"
                )
                rate = self._get_required_field(form_data, "rate")
                result = services.create_exchange_rate(
                    base_currency_code, target_currency_code, rate
                )
                self.send_response(201)
                self._send_cors_headers()
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps(result).encode("utf-8"))
            except services.ConflictException as e:
                self.send_response(409)
                self._send_cors_headers()
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"message": str(e)}).encode("utf-8"))
            except services.NotFoundException as e:
                self.send_response(404)
                self._send_cors_headers()
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"message": str(e)}).encode("utf-8"))
            except services.BadRequestException as e:
                self.send_response(400)
                self._send_cors_headers()
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"message": str(e)}).encode("utf-8"))

    def do_PATCH(self):
        if self.path.startswith("/exchangeRate/"):
            base_code, target_code = (
                self.path.split("/")[-1][:3],
                self.path.split("/")[-1][3:],
            )
            content_length = int(self.headers["Content-Length"])
            request_body = self.rfile.read(content_length)
            form_fields = parse_qs(request_body.decode("utf-8"))
            try:
                rate = self._get_required_field(form_fields, "rate")
                result = services.update_exchange_rate_by_codes(
                    base_code, target_code, rate
                )
                self.send_response(200)
                self._send_cors_headers()
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps(result).encode("utf-8"))
            except services.NotFoundException as e:
                self.send_response(404)
                self._send_cors_headers()
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"message": str(e)}).encode("utf-8"))
            except services.BadRequestException as e:
                self.send_response(400)
                self._send_cors_headers()
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"message": str(e)}).encode("utf-8"))


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    server = HTTPServer(("0.0.0.0", port), MyHandler)
    print(f"Сервер запущен на http://0.0.0.0:{port}")
    server.serve_forever()