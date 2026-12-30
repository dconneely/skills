package com.example.parcels;

import com.fasterxml.jackson.annotation.JsonFormat;
import com.fasterxml.jackson.annotation.JsonInclude;
import java.time.LocalDate;

/** A parcel as callers see it. */
@JsonInclude(JsonInclude.Include.NON_NULL)
public record ParcelView(
    Long id,
    String recipient,
    int weightGrams,
    @JsonFormat(pattern = "dd/MM/yyyy") LocalDate due,
    String carrierReference) {

  static ParcelView of(Parcel parcel) {
    return new ParcelView(
        parcel.getId(), parcel.getRecipient(), parcel.getWeightGrams(), parcel.getDue(), null);
  }
}
