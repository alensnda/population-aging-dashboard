package com.aging.dto;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

/**
 * 人口金字塔单个年龄组
 */
@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class PyramidGroupDTO {

    /** 年龄组编码（如 60-64、100+） */
    private String ageCode;

    /** 年龄组标签（如 60-64岁） */
    private String ageLabel;

    /** 下界（含），排序用 */
    private Integer ageLower;

    /** 男性人口（人，无数据为 null） */
    private Long male;

    /** 女性人口（人，无数据为 null） */
    private Long female;
}