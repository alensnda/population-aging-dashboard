package com.aging.dto;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.math.BigDecimal;

/**
 * 养老压力指数排行行
 */
@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class PressureRankDTO {

    /** 排名（从 1 开始） */
    private Integer rank;

    /** 行政区划代码 */
    private Long adcode;

    /** 地区名 */
    private String regionName;

    /** 养老压力指数（[0,1]） */
    private BigDecimal pressureIndex;

    /** 60 岁及以上占比（%） */
    private BigDecimal pct60Plus;

    /** 老年抚养比（%） */
    private BigDecimal depOld;

    /** 每千名老人机构床位数（张） */
    private BigDecimal bedsPer1000Elderly;
}