package com.aging.dto;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.math.BigDecimal;

/**
 * 城乡老龄化对比行
 */
@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class UrbanRuralRowDTO {

    /** 行政区划代码（0=全国） */
    private Long adcode;

    /** 地区名 */
    private String regionName;

    /** 年份（2010 / 2020） */
    private Integer year;

    /** 城乡：合计/城市/镇/乡村/城镇 */
    private String urbanRural;

    /** 总人口（人） */
    private Long totalPop;

    /** 60 岁及以上人口（人，2020 全国官方未公开，为 null） */
    private Long pop60Plus;

    /** 65 岁及以上人口（人，同上） */
    private Long pop65Plus;

    /** 60 岁及以上占比（%） */
    private BigDecimal pct60Plus;

    /** 65 岁及以上占比（%） */
    private BigDecimal pct65Plus;
}