package com.example.parcels;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;

/** Books collections with the carrier. */
@Component
public class CarrierClient {

  /** The carrier already has a booking for the parcel. */
  public static class AlreadyBookedException extends RuntimeException {}

  /** What the carrier needs to know. */
  public record Booking(Long parcelId, int weightGrams) {}

  /** The carrier's answer. */
  public record Confirmation(String reference) {}

  private final RestClient client;

  public CarrierClient(
      RestClient.Builder builder,
      @Value("${carrier.url}") String url,
      @Value("${carrier.key}") String key) {
    this.client = builder.baseUrl(url).defaultHeader("X-Carrier-Key", key).build();
  }

  /** Books a collection and returns the carrier's reference. */
  public String book(Long parcelId, int weightGrams) {
    return client
        .post()
        .uri("/v2/bookings")
        .body(new Booking(parcelId, weightGrams))
        .retrieve()
        .onStatus(
            status -> status == HttpStatus.CONFLICT,
            (request, response) -> {
              throw new AlreadyBookedException();
            })
        .body(Confirmation.class)
        .reference();
  }
}
