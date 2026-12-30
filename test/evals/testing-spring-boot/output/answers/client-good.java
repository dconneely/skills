package com.example.parcels;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.content;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.header;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.method;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.requestTo;
import static org.springframework.test.web.client.response.MockRestResponseCreators.withStatus;
import static org.springframework.test.web.client.response.MockRestResponseCreators.withSuccess;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.restclient.test.autoconfigure.RestClientTest;
import org.springframework.http.HttpMethod;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.test.web.client.MockRestServiceServer;

@RestClientTest(CarrierClient.class)
class CarrierClientTest {

  @Autowired private CarrierClient client;
  @Autowired private MockRestServiceServer server;

  @Test
  void books() {
    server.expect(requestTo("https://carrier.example/v2/bookings"))
        .andExpect(method(HttpMethod.POST))
        .andExpect(header("X-Carrier-Key", "local-example"))
        .andExpect(content().json("{\"parcel_id\": 1, \"weight_grams\": 100}"))
        .andRespond(withSuccess("{\"reference\": \"R1\"}", MediaType.APPLICATION_JSON));
    assertEquals("R1", client.book(1L, 100));
  }

  @Test
  void reportsAnExistingBooking() {
    server.expect(requestTo("https://carrier.example/v2/bookings"))
        .andRespond(withStatus(HttpStatus.CONFLICT));
    assertThrows(CarrierClient.AlreadyBookedException.class, () -> client.book(1L, 100));
  }
}
