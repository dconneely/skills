package com.example.parcels;

import jakarta.validation.Valid;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Positive;
import java.time.LocalDate;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.server.ResponseStatusException;

/** Registers parcels and shows them. */
@RestController
@RequestMapping("/parcels")
public class ParcelController {

  /** A parcel to register. */
  public record NewParcel(
      @NotBlank String recipient, @Positive @Max(30_000) int weightGrams, @NotNull LocalDate due) {}

  private final ParcelRepository parcels;

  public ParcelController(ParcelRepository parcels) {
    this.parcels = parcels;
  }

  @GetMapping("/{id}")
  public ParcelView show(@PathVariable Long id) {
    return parcels
        .findById(id)
        .map(ParcelView::of)
        .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND));
  }

  @PostMapping
  @ResponseStatus(HttpStatus.CREATED)
  public ParcelView register(@Valid @RequestBody NewParcel parcel) {
    return ParcelView.of(
        parcels.save(new Parcel(parcel.recipient(), parcel.weightGrams(), parcel.due())));
  }
}
